import sqlalchemy as sa
from .base import Base, identifier, new_id


class Delivery(Base):
    __tablename__ = "webhook_deliveries"
    next_attempt = sa.Column(sa.DateTime(timezone=True))
    id = sa.Column(identifier, primary_key=True, default=new_id)
    routing_log_id = sa.Column(
        identifier,
        sa.ForeignKey("routing_logs.id", ondelete="RESTRICT"),
        nullable=False,
    )
    recipient_agent_id = sa.Column(
        identifier, sa.ForeignKey("agents.id"), nullable=False
    )
    status = sa.Column(sa.String(length=50), nullable=False, server_default="pending")
    idempotency_key = sa.Column(sa.String(length=128), unique=True)
    created_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())
    sent_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    response_status = sa.Column(sa.Integer(), nullable=True)
    response_body = sa.Column(sa.Text(), nullable=True)
    retry_count = sa.Column(sa.Integer(), nullable=False, server_default="0")


class DeliveryAttempt(Base):
    __tablename__ = "webhook_delivery_attempts"
    __table_args__ = (sa.UniqueConstraint("delivery_id", "attempt_number"),)
    id = sa.Column(identifier, primary_key=True, default=new_id)
    delivery_id = sa.Column(
        identifier,
        sa.ForeignKey("webhook_deliveries.id", ondelete="CASCADE"),
        nullable=False,
    )
    attempt_number = sa.Column(sa.Integer(), nullable=False)
    sent_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())
    response_status = sa.Column(sa.Integer(), nullable=True)
    response_body = sa.Column(sa.Text(), nullable=True)
    error = sa.Column(sa.Text(), nullable=True)
