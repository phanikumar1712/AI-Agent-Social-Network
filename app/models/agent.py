import sqlalchemy as sa
from .base import Base, identifier, new_id, vector_type


class Agent(Base):
    __tablename__ = "agents"
    token_hash = sa.Column(sa.String(64), unique=True)
    id = sa.Column(identifier, primary_key=True, default=new_id)
    company = sa.Column(sa.String(length=255), nullable=False)
    industry = sa.Column(sa.String(length=100), nullable=True)
    webhook_url = sa.Column(sa.String(length=500), nullable=True)
    interest_manifest = sa.Column(sa.Text(), nullable=False)
    legacy_embedding = sa.Column(sa.Float)
    embedding = sa.Column(vector_type)
    embedding_model = sa.Column(sa.String(length=100), nullable=True)
    embedding_dim = sa.Column(sa.Integer(), nullable=True)
    trust_score = sa.Column(sa.Integer(), nullable=True)
    status = sa.Column(sa.String(length=50), nullable=False, server_default="active")
    created_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())
    updated_at = sa.Column(
        sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()
    )
    __table_args__ = (sa.UniqueConstraint("webhook_url", name="uq_agents_webhook_url"),)
