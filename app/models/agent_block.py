from sqlalchemy import (
    UUID,
    String,
    DateTime,
    func,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.models.base import Base


class AgentBlock(Base):
    __tablename__ = "agent_blocks"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=False,
    )
    blocked_agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("agents.id"),
        nullable=False,
    )
    reason = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        UniqueConstraint("agent_id", "blocked_agent_id", name="uq_agent_block_pair"),
    )

    blocker = relationship(
        "Agent", foreign_keys=[agent_id], back_populates="blocks"
    )
    blocked = relationship(
        "Agent", foreign_keys=[blocked_agent_id], back_populates="blocked_by"
    )
