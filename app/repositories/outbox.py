import json
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, text
from uuid import UUID, uuid4

from app.models.outbox_event import OutboxEvent


def create_outbox_event(
    session: Session,
    aggregate_id: UUID,
    event_type: str,
    payload: dict,
    aggregate_type: str = "agent",
) -> OutboxEvent:
    """Insert a new outbox event with ``pending`` status.

    The ``id`` is generated as a UUID string.
    """
    event_id = str(uuid4())
    event = OutboxEvent(
        id=event_id,
        event_type=event_type,
        aggregate_type=aggregate_type,
        aggregate_id=str(aggregate_id),
        payload=json(payload) if payload else "{}",
        status="pending",
    )
    session.add(event)
    session.commit()
    session.refresh(event)
    return event


def claim_pending_event(
    session: Session,
    max_attempts: int = 3,
) -> Optional[OutboxEvent]:
    """Claim one pending outbox event using ``FOR UPDATE SKIP LOCKED``.

    Returns the event row if one is available, otherwise ``None``.
    The caller should commit the transaction after processing;
    the event status will be updated by the caller.
    """
    stmt = (
        select(OutboxEvent)
        .where(OutboxEvent.status == "pending")
        .order_by(OutboxEvent.created_at.asc())
        .limit(1)
        .with_for_update(skip_locked=True)
    )
    result = session.execute(stmt)
    event = result.scalar_one_or_none()
    return event


def mark_published(session: Session, event_id: str) -> bool:
    """Mark an outbox event as published.

    Sets ``status = 'published'`` and ``published_at`` to the current time.
    Returns ``True`` if the event was found and updated, ``False`` otherwise.
    """
    from sqlalchemy import update as sa_update

    stmt = (
        sa_update(OutboxEvent)
        .where(OutboxEvent.id == event_id)
        .values(status="published", published_at=func.now())
        .execution_options(synchronize_session="fetch")
    )
    result = session.execute(stmt)
    session.commit()
    return result.rowcount > 0


def mark_failed(session: Session, event_id: str, error: str) -> bool:
    """Mark an outbox event as failed.

    Increments ``attempts`` and sets ``status = 'failed'``.
    Returns ``True`` if the event was found and updated.
    """
    from sqlalchemy import update as sa_update

    stmt = (
        sa_update(OutboxEvent)
        .where(OutboxEvent.id == event_id)
        .values(
            attempts=OutboxEvent.attempts + 1,
            status="failed",
        )
        .execution_options(synchronize_session="fetch")
    )
    result = session.execute(stmt)
    session.commit()
    return result.rowcount > 0


def recover_event(session: Session, event_id: str) -> bool:
    """Recover a failed event back to ``pending`` status.

    Resets ``attempts`` to 0 and sets ``status = 'pending'``.
    Returns ``True`` if the event was found and updated.
    """
    from sqlalchemy import update as sa_update

    stmt = (
        sa_update(OutboxEvent)
        .where(OutboxEvent.id == event_id)
        .values(
            status="pending",
            attempts=0,
        )
        .execution_options(synchronize_session="fetch")
    )
    result = session.execute(stmt)
    session.commit()
    return result.rowcount > 0
