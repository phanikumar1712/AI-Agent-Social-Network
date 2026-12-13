from sqlalchemy import (
    UUID,
    String,
    Boolean,
    DateTime,
    func,
    JSON,
)
from sqlalchemy.orm import relationship

from app.models.base import Base


class OutboxEvent(Base):
    __tablename__ = "outbox_events"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    aggregate_id = Column(UUID(as_uuid=True), nullable=False)
    event_type = Column(String(100), nullable=False)
    payload = Column(JSON, nullable=False)
    status = Column(
        String(50),
        nullable=False,
        server_default="pending",
    )
    retry_count = Column(Integer, nullable=False, server_default="0")
    available_at = Column(DateTime(timezone=True), server_default=func.now())
    leased_at = Column(DateTime(timezone=True), nullable=True)
    published_at = Column(DateTime(timezone=True), nullable=True)
    error_info = Column(Text, nullable=True)

    def is_pending(self) -> bool:
        return self.status == "pending"
