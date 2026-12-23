"""
Database engine and session management (SQLAlchemy 2.0).

Because we use SQLAlchemy ORM, the exact same Python models work with:
- SQLite (zero-setup local dev in Milestone 2)
- PostgreSQL (production-style Docker Compose & Kubernetes in Milestones 6+)
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from backend.config import DATABASE_URL

# SQLite needs `check_same_thread=False` when accessed across FastAPI worker threads.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency that opens a DB session per request and always closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
