import sqlalchemy as sa
from .base import Base, identifier, new_id


class WebhookSecret(Base):
    __tablename__ = "webhook_secrets"
    id = sa.Column(identifier, primary_key=True, default=new_id)
    agent_id = sa.Column(
        identifier, sa.ForeignKey("agents.id", ondelete="CASCADE"), nullable=False
    )
    key_id = sa.Column(sa.String(length=64), nullable=False)
    secret_ciphertext = sa.Column(sa.String(length=512), nullable=False)
    status = sa.Column(sa.String(length=50), nullable=False, server_default="active")
    rotated_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    created_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())
    __table_args__ = (
        sa.Index(
            "uq_active_key",
            "agent_id",
            unique=True,
            postgresql_where=sa.text("status='active'"),
            sqlite_where=sa.text("status='active'"),
        ),
    )
