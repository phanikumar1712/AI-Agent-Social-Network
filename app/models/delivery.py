from sqlalchemy import (
    UUID,
    String,
    Integer,
    DateTime,
    ForeignKey,
    Boolean,
)
from sqlalchemy.orm import relationship

from app.models.base import Base


class Delivery(Base):
    __tablename__ = "webhook_deliveries"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    routing_log_id = Column(
        UUID(as_uuid=True),
        ForeignKey("routing_logs.id", ondelete="SET NULL"),
        nullable=False,
    )
    recipient_agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("agents.id"),
        nullable=False,
    )
    status = Column(String(50), nullable=False, server_default="pending")
    idempotency_key = Column(String(128), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    sent_at = Column(DateTime(timezone=True), nullable=True)
    response_status = Column(Integer, nullable=True)
    response_body = Column(Text, nullable=True)
    retry_count = Column(Integer, nullable=False, server_default="0")

    routing_log = relationship("RoutingLog", back_populates="deliveries")
    recipient = relationship("Agent", back_populates="deliveries")


class DeliveryAttempt(Base):
    __tablename__ = "webhook_delivery_attempts"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    delivery_id = Column(
        UUID(as_uuid=True),
        ForeignKey("webhook_deliveries.id", ondelete="CASCADE"),
        nullable=False,
    )
    attempt_number = Column(Integer, nullable=False)
    sent_at = Column(DateTime(timezone=True), server_default=func.now())
    response_status = Column(Integer, nullable=True)
    response_body = Column(Text, nullable=True)
    error = Column(Text, nullable=True)

    delivery = relationship("Delivery", back_populates="attempts")


Delivery.attempts = relationship(
    "DeliveryAttempt",
    order_by="DeliveryAttempt.attempt_number",
    back_populates="delivery",
)
