from sqlalchemy import (
    Column,
    String,
    Text,
    Integer,
    DateTime,
    func,
    select,
)
from sqlalchemy.orm import relationship

from app.models.base import Base


class OutboxEvent(Base):
    """Model for durable outbox events.

    Stores events that need to be reliably delivered to an external broker.
    Claims use ``FOR UPDATE SKIP LOCKED`` to avoid duplicate processing.
    """

    __tablename__ = "outbox_events"

    id = Column(String, primary_key=True)
    event_type = Column(String, nullable=False)
    aggregate_type = Column(String, nullable=False)
    aggregate_id = Column(String, nullable=False)
    payload = Column(Text, nullable=False)
    status = Column(
        String,
        nullable=False,
        server_default="pending",
    )
    attempts = Column(Integer, nullable=False, server_default="0")
    max_attempts = Column(Integer, nullable=False, server_default="3")
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    updated_at = Column(
        DateTime(timezone=True),
        onupdate=func.now(),
    )
    published_at = Column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        index("ix_outbox_status_attempts", "status", "attempts"),
    )
