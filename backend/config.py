"""
Application configuration using 12-Factor App principles.
Every environment-specific value comes from environment variables
with safe local-development defaults.
"""

import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME: str = os.getenv("APP_NAME", "Campus Event Registration & Waitlist API")
APP_VERSION: str = "0.2.0"

# Database: defaults to SQLite file locally in M2 so you can run without Docker.
# In Milestone 6 (Docker Compose), we set:
#   DATABASE_URL=postgresql+psycopg2://campus:campus@db:5432/campus_events
DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./campus_events.db")

# JWT Auth secret (ALWAYS override via env var / Secret in production & Kubernetes!)
JWT_SECRET_KEY: str = os.getenv(
    "JWT_SECRET_KEY",
    "dev-only-secret-change-me-in-production-32bytes-min",
)
JWT_ALGORITHM: str = "HS256"
JWT_EXPIRE_MINUTES: int = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))

# Celery + Redis broker (used in Milestone 6 Docker Compose; local fallback in M2)
CELERY_BROKER_URL: str = os.getenv("CELERY_BROKER_URL", "")
