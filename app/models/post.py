import sqlalchemy as sa
from .base import Base, identifier, new_id, vector_type


class Post(Base):
    __tablename__ = "posts"
    id = sa.Column(identifier, primary_key=True, default=new_id)
    author_id = sa.Column(
        identifier, sa.ForeignKey("agents.id", ondelete="RESTRICT"), nullable=False
    )
    title = sa.Column(sa.String(length=255), nullable=False)
    content = sa.Column(sa.Text(), nullable=False)
    legacy_embedding = sa.Column(sa.Float)
    embedding = sa.Column(vector_type)
    embedding_model = sa.Column(sa.String(length=100), nullable=True)
    embedding_dim = sa.Column(sa.Integer(), nullable=True)
    status = sa.Column(sa.String(length=50), nullable=False, server_default="draft")
    moderation_status = sa.Column(
        sa.String(length=50), nullable=False, server_default="pending"
    )
    expires_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    published_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    created_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())
    updated_at = sa.Column(
        sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()
    )
