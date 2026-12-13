from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID

from app.models.outbox_event import OutboxEvent


def create_outbox_event(
    session: Session,
    aggregate_id: UUID,
    event_type: str,
    payload: dict,
) -> OutboxEvent:
    """Insert an outbox event row and commit immediately.

    In the full transactional service this runs inside the same transaction
    as the post creation. Here we keep it thin so the service layer can
    control the transaction boundary.
    """
    event = OutboxEvent(
        aggregate_id=aggregate_id,
        event_type=event_type,
        payload=payload,
    )
    session.add(event)
    session.flush()
    return event


def get_outbox_event(session: Session, event_id: UUID) -> Optional[OutboxEvent]:
    from sqlalchemy import select
    stmt = select(OutboxEvent).where(OutboxEvent.id == event_id)
    return session.execute(stmt).scalar_one_or_none()
