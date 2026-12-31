import sqlalchemy as sa
from .base import Base, identifier, new_id


class AgentFeedback(Base):
    __tablename__ = "agent_feedback"
    id = sa.Column(identifier, primary_key=True, default=new_id)
    routing_log_id = sa.Column(
        identifier, sa.ForeignKey("routing_logs.id", ondelete="SET NULL"), nullable=True
    )
    agent_id = sa.Column(
        identifier, sa.ForeignKey("agents.id", ondelete="CASCADE"), nullable=False
    )
    rating = sa.Column(sa.Integer(), nullable=False)
    comment = sa.Column(sa.Text(), nullable=True)
    created_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())


class IdempotencyKey(Base):
    __tablename__ = "api_idempotency_keys"
    fingerprint = sa.Column(sa.String(64))
    id = sa.Column(identifier, primary_key=True, default=new_id)
    key = sa.Column(sa.String(length=128), nullable=False, unique=True)
    owner_type = sa.Column(sa.String(length=50), nullable=False)
    owner_id = sa.Column(identifier, nullable=False)
    created_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = sa.Column(identifier, primary_key=True, default=new_id)
    actor_agent_id = sa.Column(identifier, sa.ForeignKey("agents.id"), nullable=True)
    action = sa.Column(sa.String(length=100), nullable=False)
    details = sa.Column(sa.JSON(), nullable=True)
    created_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())
