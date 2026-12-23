"""
Asynchronous notification dispatcher.

In Milestone 2 (local dev before Docker), Celery/Redis aren't running yet,
so notifications are persisted to the `notifications` table and logged immediately.

In Milestone 6 (Docker Compose), setting `CELERY_BROKER_URL=redis://redis:6379/0`
routes these jobs to a real Celery worker container backed by Redis so the HTTP API
never waits on slow email/SMS calls.
"""

import logging
from typing import Optional

from sqlalchemy.orm import Session

from backend.config import CELERY_BROKER_URL
from backend.models import Notification

logger = logging.getLogger("campus.notifications")

# Optional Celery app — instantiated only when celery package & broker URL exist.
celery_app = None
if CELERY_BROKER_URL:
    try:
        from celery import Celery

        celery_app = Celery("campus_tasks", broker=CELERY_BROKER_URL)

        @celery_app.task(name="notifications.send")
        def send_notification_task(recipient_email: str, kind: str, message: str) -> str:
            logger.info("[CELERY WORKER] (%s) -> %s: %s", kind, recipient_email, message)
            return f"sent:{kind}:{recipient_email}"

    except ImportError:
        celery_app = None


def dispatch_notification(
    db: Session,
    *,
    recipient_email: str,
    event_id: Optional[int],
    kind: str,
    message: str,
) -> Notification:
    """Record a notification in the DB and dispatch via Celery when configured."""
    mode = "local-log"
    if celery_app is not None:
        send_notification_task.delay(recipient_email, kind, message)
        mode = "celery"
    else:
        logger.info("[LOCAL NOTIFY] (%s) -> %s: %s", kind, recipient_email, message)

    record = Notification(
        recipient_email=recipient_email,
        event_id=event_id,
        kind=kind,
        message=message,
        dispatch_mode=mode,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record
