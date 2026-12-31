import sqlalchemy as sa
from .base import Base, identifier, new_id


class PlatformPolicy(Base):
    __tablename__ = "platform_policies"
    id = sa.Column(identifier, primary_key=True, default=new_id)
    category = sa.Column(sa.String(length=100), nullable=False)
    excluded_industries = sa.Column(sa.JSON(), nullable=False, server_default="[]")
    created_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())
    updated_at = sa.Column(
        sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()
    )
