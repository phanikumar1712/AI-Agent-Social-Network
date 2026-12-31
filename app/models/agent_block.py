import sqlalchemy as sa
from .base import Base, identifier, new_id


class AgentBlock(Base):
    __tablename__ = "agent_blocks"
    id = sa.Column(identifier, primary_key=True, default=new_id)
    agent_id = sa.Column(identifier, nullable=False)
    blocked_agent_id = sa.Column(identifier, nullable=False)
    reason = sa.Column(sa.String(length=255), nullable=True)
    created_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())
    __table_args__ = (
        sa.UniqueConstraint("agent_id", "blocked_agent_id", name="uq_agent_block_pair"),
    )
