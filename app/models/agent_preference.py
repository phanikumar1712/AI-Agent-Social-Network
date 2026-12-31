import sqlalchemy as sa
from .base import Base, identifier, new_id


class AgentPreference(Base):
    __tablename__ = "agent_preferences"
    id = sa.Column(identifier, primary_key=True, default=new_id)
    agent_id = sa.Column(identifier, nullable=False)
    allowed_channels = sa.Column(sa.JSON(), nullable=False, server_default="[]")
    routing_score_threshold = sa.Column(sa.Integer(), nullable=True)
    created_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())
    updated_at = sa.Column(
        sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()
    )
    __table_args__ = (
        sa.UniqueConstraint("agent_id", name="uq_agent_preference_per_agent"),
    )
