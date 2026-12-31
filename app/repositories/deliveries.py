from datetime import datetime, timezone, timedelta
from random import uniform
from sqlalchemy import select, or_, func
from app.models import Delivery, DeliveryAttempt
from app.services.webhook_retry import WebhookRetry
from app.core.config import settings


def due(db):
    # A recipient may immediately call back into the API. Never lock its agent row.
    query = (
        select(Delivery)
        .where(
            Delivery.status == "pending",
            or_(Delivery.next_attempt.is_(None), Delivery.next_attempt <= func.now()),
        )
        .order_by(Delivery.created_at)
        .limit(1)
        .with_for_update(skip_locked=True)
    )
    if db.get_bind().dialect.name != "postgresql":
        return db.scalar(query)
    busy = []
    while (
        job := db.scalar(query.where(Delivery.recipient_agent_id.not_in(busy)))
    ) is not None:
        if db.scalar(
            select(
                func.pg_try_advisory_xact_lock(func.hashtext(job.recipient_agent_id))
            )
        ):
            return job
        busy.append(job.recipient_agent_id)
    return None


def record(db, job, status, error=None):
    attempt = job.retry_count + 1
    job.response_status = status
    db.add(
        DeliveryAttempt(
            delivery_id=job.id,
            attempt_number=attempt,
            response_status=status,
            error=error,
        )
    )
    now = datetime.now(timezone.utc)
    if status and 200 <= status < 300:
        job.status = "completed"
        job.sent_at = now
    elif (
        attempt <= settings.webhook_retries
        and WebhookRetry().classify(status or 0, error) == "retryable"
    ):
        job.retry_count = attempt
        job.next_attempt = now + timedelta(seconds=min(300, 2**attempt) + uniform(0, 1))
    else:
        job.status = "dead_letter"
