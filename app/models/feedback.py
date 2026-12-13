from sqlalchemy import (
    UUID,
    String,
    Integer,
    DateTime,
    func,
    JSON,
)
from sqlalchemy.orm import relationship

from app.models.base import Base


class AgentFeedback(Base):
    __tablename__ = "agent_feedback"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    routing_log_id = Column(
        UUID(as_uuid=True),
        ForeignKey("routing_logs.id", ondelete="SET NULL"),
        nullable=True,
    )
    agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=False,
    )
    rating = Column(Integer, nullable=False)
    comment = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    routing_log = relationship("RoutingLog", back_populates="feedback")
    agent = relationship("Agent", back_populates="feedback")


class ApiIdempotencyKey(Base):
    __tablename__ = "api_idempotency_keys"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    key = Column(String(128), nullable=False, unique=True)
    owner_type = Column(String(50), nullable=False)  # e.g., "agent", "post"
    owner_id = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    @classmethod
    def get_by_key(cls, session, key):
        return session.query(cls).filter(cls.key == key).first()


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    actor_agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("agents.id"),
        nullable=True,
    )
    action = Column(String(100), nullable=False)
    details = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    actor = relationship("Agent", foreign_keys=[actor_agent_id])
