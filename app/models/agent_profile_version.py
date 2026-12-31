import sqlalchemy as sa
from .base import Base, identifier, new_id, vector_type


class AgentProfileVersion(Base):
    __tablename__ = "agent_profile_versions"
    __table_args__ = (sa.UniqueConstraint("agent_id", "version"),)
    id = sa.Column(identifier, primary_key=True, default=new_id)
    agent_id = sa.Column(
        identifier, sa.ForeignKey("agents.id", ondelete="CASCADE"), nullable=False
    )
    version = sa.Column(sa.Integer(), nullable=False)
    manifest = sa.Column(sa.JSON(), nullable=False)
    legacy_embedding = sa.Column(sa.Float)
    embedding = sa.Column(vector_type)
    embedding_model = sa.Column(sa.String(length=100), nullable=True)
    embedding_dim = sa.Column(sa.Integer(), nullable=True)
    change_source = sa.Column(sa.String(length=50), nullable=False)
    summary = sa.Column(sa.String(length=255), nullable=True)
    created_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())
