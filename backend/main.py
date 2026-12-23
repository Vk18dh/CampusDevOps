"""
Campus Event Registration & Live Waitlist Management Platform
Milestone 2: Full REST API backed by SQLAlchemy (PostgreSQL-ready),
JWT Auth, Admin Stats, Notification Audit Log, and Static Frontend.
"""

from contextlib import asynccontextmanager
from pathlib import Path
from typing import List, Literal, Optional

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.auth import (
    create_access_token,
    get_current_user,
    hash_password,
    require_admin,
    verify_password,
)
from backend.config import APP_NAME, APP_VERSION, DATABASE_URL
from backend.database import Base, engine, get_db
from backend.models import Event, Notification, Registration, User
from backend.tasks import dispatch_notification

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Create database tables on startup (replaced by Alembic migrations in larger prod apps)."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=APP_NAME,
    description="Milestone 2 API with JWT Auth, SQLAlchemy persistence, FIFO waitlist promotion, and async notification hooks.",
    version=APP_VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


# ---------------------------------------------------------------------------
# Pydantic Schemas
# ---------------------------------------------------------------------------
class UserRegister(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, examples=["Alice"])
    email: str = Field(..., min_length=5, max_length=150, examples=["alice@campus.edu"])
    password: str = Field(..., min_length=6, max_length=100, examples=["secret123"])
    role: Literal["student", "admin"] = "student"


class UserLogin(BaseModel):
    email: str = Field(..., examples=["alice@campus.edu"])
    password: str = Field(..., examples=["secret123"])


class UserOut(BaseModel):
    id: int
    name: str
    email: str
    role: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class EventCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=120, examples=["Docker 101 Workshop"])
    description: str = Field(default="", max_length=500, examples=["Hands-on containers lab"])
    location: str = Field(default="Campus Auditorium", max_length=120)
    capacity: int = Field(..., ge=1, le=5000, examples=[2])


class EventSummary(BaseModel):
    id: int
    title: str
    description: str
    location: str
    capacity: int
    confirmed_count: int
    waitlist_count: int
    seats_remaining: int


class RegistrationOut(BaseModel):
    id: int
    event_id: int
    student_name: str
    student_email: str
    status: Literal["CONFIRMED", "WAITLISTED"]
    waitlist_position: Optional[int] = None
    registered_at: str


class EventDetail(EventSummary):
    confirmed: List[RegistrationOut]
    waitlist: List[RegistrationOut]


class CancelResponse(BaseModel):
    message: str
    cancelled_email: str
    promoted_student: Optional[RegistrationOut] = None


class NotificationOut(BaseModel):
    id: int
    recipient_email: str
    event_id: Optional[int]
    kind: str
    message: str
    dispatch_mode: str
    created_at: str


class AdminStats(BaseModel):
    total_users: int
    total_events: int
    total_confirmed: int
    total_waitlisted: int
    total_notifications: int
    events: List[EventSummary]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _db_backend_label() -> str:
    return "postgresql" if DATABASE_URL.startswith("postgres") else "sqlite"


def _event_or_404(db: Session, event_id: int) -> Event:
    event = db.query(Event).filter(Event.id == event_id).first()
    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with id={event_id} not found.",
        )
    return event


def _summarize_event(db: Session, event: Event) -> EventSummary:
    confirmed_count = (
        db.query(func.count(Registration.id))
        .filter(Registration.event_id == event.id, Registration.status == "CONFIRMED")
        .scalar()
        or 0
    )
    waitlist_count = (
        db.query(func.count(Registration.id))
        .filter(Registration.event_id == event.id, Registration.status == "WAITLISTED")
        .scalar()
        or 0
    )
    return EventSummary(
        id=event.id,
        title=event.title,
        description=event.description,
        location=event.location,
        capacity=event.capacity,
        confirmed_count=confirmed_count,
        waitlist_count=waitlist_count,
        seats_remaining=max(0, event.capacity - confirmed_count),
    )


def _registration_out(reg: Registration, waitlist_position: Optional[int] = None) -> RegistrationOut:
    return RegistrationOut(
        id=reg.id,
        event_id=reg.event_id,
        student_name=reg.user.name,
        student_email=reg.user.email,
        status=reg.status,
        waitlist_position=waitlist_position,
        registered_at=reg.created_at.isoformat(),
    )


# ---------------------------------------------------------------------------
# System & Frontend Routes
# ---------------------------------------------------------------------------
@app.get("/", include_in_schema=False)
def serve_frontend():
    index_file = FRONTEND_DIR / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return {"message": "API is running. Visit /docs for Swagger UI."}


@app.get("/health", tags=["System"])
def health_check():
    """Liveness endpoint used by Docker Compose & Kubernetes probes."""
    return {
        "status": "ok",
        "service": "campus-event-api",
        "version": APP_VERSION,
        "storage": _db_backend_label(),
    }


# ---------------------------------------------------------------------------
# Authentication Routes
# ---------------------------------------------------------------------------
@app.post("/auth/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED, tags=["Auth"])
def register_user(payload: UserRegister, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"An account with email {email} already exists.",
        )

    user = User(
        name=payload.name.strip(),
        email=email,
        password_hash=hash_password(payload.password),
        role=payload.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(user)
    return TokenResponse(
        access_token=token,
        user=UserOut(id=user.id, name=user.name, email=user.email, role=user.role),
    )


@app.post("/auth/login", response_model=TokenResponse, tags=["Auth"])
def login_user(payload: UserLogin, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    token = create_access_token(user)
    return TokenResponse(
        access_token=token,
        user=UserOut(id=user.id, name=user.name, email=user.email, role=user.role),
    )


@app.get("/auth/me", response_model=UserOut, tags=["Auth"])
def get_me(current_user: User = Depends(get_current_user)):
    return UserOut(
        id=current_user.id,
        name=current_user.name,
        email=current_user.email,
        role=current_user.role,
    )


# ---------------------------------------------------------------------------
# Event Routes
# ---------------------------------------------------------------------------
@app.get("/events", response_model=List[EventSummary], tags=["Events"])
def list_events(db: Session = Depends(get_db)):
    events = db.query(Event).order_by(Event.id.asc()).all()
    return [_summarize_event(db, event) for event in events]


@app.post("/events", response_model=EventSummary, status_code=status.HTTP_201_CREATED, tags=["Events"])
def create_event(
    payload: EventCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Admin-only: create a new campus event with a fixed seat capacity."""
    event = Event(
        title=payload.title.strip(),
        description=payload.description.strip(),
        location=payload.location.strip(),
        capacity=payload.capacity,
        created_by=admin.id,
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return _summarize_event(db, event)


@app.get("/events/{event_id}", response_model=EventDetail, tags=["Events"])
def get_event_detail(event_id: int, db: Session = Depends(get_db)):
    event = _event_or_404(db, event_id)
    summary = _summarize_event(db, event)

    confirmed = (
        db.query(Registration)
        .filter(Registration.event_id == event.id, Registration.status == "CONFIRMED")
        .order_by(Registration.created_at.asc(), Registration.id.asc())
        .all()
    )
    waitlist = (
        db.query(Registration)
        .filter(Registration.event_id == event.id, Registration.status == "WAITLISTED")
        .order_by(Registration.created_at.asc(), Registration.id.asc())
        .all()
    )

    return EventDetail(
        **summary.model_dump(),
        confirmed=[_registration_out(r) for r in confirmed],
        waitlist=[_registration_out(r, waitlist_position=i + 1) for i, r in enumerate(waitlist)],
    )


@app.delete("/events/{event_id}", tags=["Events"])
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    """Admin-only: delete an event and its registrations."""
    event = _event_or_404(db, event_id)
    db.delete(event)
    db.commit()
    return {"message": f"Event '{event.title}' deleted.", "id": event_id}


# ---------------------------------------------------------------------------
# Registration & Automatic FIFO Waitlist Promotion Routes
# ---------------------------------------------------------------------------
@app.post(
    "/events/{event_id}/register",
    response_model=RegistrationOut,
    status_code=status.HTTP_201_CREATED,
    tags=["Registrations"],
)
def register_for_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Register the authenticated student for an event (or add them to the FIFO waitlist)."""
    event = _event_or_404(db, event_id)

    existing = (
        db.query(Registration)
        .filter(Registration.event_id == event.id, Registration.user_id == current_user.id)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"{current_user.email} is already {existing.status} for this event.",
        )

    confirmed_count = (
        db.query(func.count(Registration.id))
        .filter(Registration.event_id == event.id, Registration.status == "CONFIRMED")
        .scalar()
        or 0
    )

    if confirmed_count < event.capacity:
        reg_status = "CONFIRMED"
        waitlist_position = None
        msg = f"You are CONFIRMED for '{event.title}'."
    else:
        reg_status = "WAITLISTED"
        waitlist_count = (
            db.query(func.count(Registration.id))
            .filter(Registration.event_id == event.id, Registration.status == "WAITLISTED")
            .scalar()
            or 0
        )
        waitlist_position = waitlist_count + 1
        msg = f"'{event.title}' is full. You are on the waitlist at position #{waitlist_position}."

    reg = Registration(event_id=event.id, user_id=current_user.id, status=reg_status)
    db.add(reg)
    db.commit()
    db.refresh(reg)

    dispatch_notification(
        db,
        recipient_email=current_user.email,
        event_id=event.id,
        kind=reg_status,
        message=msg,
    )
    return _registration_out(reg, waitlist_position=waitlist_position)


@app.delete("/events/{event_id}/register", response_model=CancelResponse, tags=["Registrations"])
def cancel_my_registration(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Cancel the authenticated user's registration and auto-promote waitlist #1 if needed."""
    event = _event_or_404(db, event_id)

    reg = (
        db.query(Registration)
        .filter(Registration.event_id == event.id, Registration.user_id == current_user.id)
        .first()
    )
    if reg is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"You do not have a registration for event id={event_id}.",
        )

    was_confirmed = reg.status == "CONFIRMED"
    db.delete(reg)
    db.flush()

    promoted_out: Optional[RegistrationOut] = None
    if was_confirmed:
        # FIFO: earliest created_at (tie-broken by smallest id)
        next_in_line = (
            db.query(Registration)
            .filter(Registration.event_id == event.id, Registration.status == "WAITLISTED")
            .order_by(Registration.created_at.asc(), Registration.id.asc())
            .first()
        )
        if next_in_line is not None:
            next_in_line.status = "CONFIRMED"
            db.flush()
            promoted_out = _registration_out(next_in_line)

    db.commit()

    dispatch_notification(
        db,
        recipient_email=current_user.email,
        event_id=event.id,
        kind="CANCELLED",
        message=f"Your registration for '{event.title}' has been cancelled.",
    )
    if promoted_out is not None:
        dispatch_notification(
            db,
            recipient_email=promoted_out.student_email,
            event_id=event.id,
            kind="PROMOTED",
            message=f"A seat opened up! You have been promoted to CONFIRMED for '{event.title}'.",
        )

    return CancelResponse(
        message=(
            "Confirmed registration cancelled. Waitlisted student promoted."
            if promoted_out
            else "Registration cancelled."
        ),
        cancelled_email=current_user.email,
        promoted_student=promoted_out,
    )


@app.get("/notifications/me", response_model=List[NotificationOut], tags=["Notifications"])
def my_notifications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = (
        db.query(Notification)
        .filter(Notification.recipient_email == current_user.email)
        .order_by(Notification.id.desc())
        .all()
    )
    return [
        NotificationOut(
            id=n.id,
            recipient_email=n.recipient_email,
            event_id=n.event_id,
            kind=n.kind,
            message=n.message,
            dispatch_mode=n.dispatch_mode,
            created_at=n.created_at.isoformat(),
        )
        for n in rows
    ]


# ---------------------------------------------------------------------------
# Admin Dashboard Stats
# ---------------------------------------------------------------------------
@app.get("/admin/stats", response_model=AdminStats, tags=["Admin"])
def admin_stats(
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    events = db.query(Event).order_by(Event.id.asc()).all()
    return AdminStats(
        total_users=db.query(func.count(User.id)).scalar() or 0,
        total_events=len(events),
        total_confirmed=(
            db.query(func.count(Registration.id))
            .filter(Registration.status == "CONFIRMED")
            .scalar()
            or 0
        ),
        total_waitlisted=(
            db.query(func.count(Registration.id))
            .filter(Registration.status == "WAITLISTED")
            .scalar()
            or 0
        ),
        total_notifications=db.query(func.count(Notification.id)).scalar() or 0,
        events=[_summarize_event(db, ev) for ev in events],
    )
