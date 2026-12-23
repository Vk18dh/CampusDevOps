"""
SQLAlchemy ORM Models (Database Tables).

Tables:
1. users         - Students and admins with bcrypt-hashed passwords
2. events        - Campus events with fixed seat capacity
3. registrations - Student <-> Event link with status (CONFIRMED / WAITLISTED)
4. notifications - Audit log of async notifications (waitlist promotions, confirmations)
"""

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship

from backend.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="student")  # "student" or "admin"
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    registrations = relationship("Registration", back_populates="user")


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(120), nullable=False)
    description = Column(String(500), default="", nullable=False)
    location = Column(String(120), default="Campus Auditorium", nullable=False)
    capacity = Column(Integer, nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    registrations = relationship(
        "Registration",
        back_populates="event",
        cascade="all, delete-orphan",
    )


class Registration(Base):
    __tablename__ = "registrations"
    __table_args__ = (
        # Database-level guarantee: a student can never double-register for the same event.
        UniqueConstraint("event_id", "user_id", name="uq_event_user_registration"),
    )

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(20), nullable=False)  # "CONFIRMED" or "WAITLISTED"
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    event = relationship("Event", back_populates="registrations")
    user = relationship("User", back_populates="registrations")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    recipient_email = Column(String(150), nullable=False, index=True)
    event_id = Column(Integer, ForeignKey("events.id", ondelete="SET NULL"), nullable=True)
    kind = Column(String(40), nullable=False)  # "CONFIRMED", "WAITLISTED", "PROMOTED", "CANCELLED"
    message = Column(String(500), nullable=False)
    dispatch_mode = Column(String(20), nullable=False, default="local-log")  # "celery" or "local-log"
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
