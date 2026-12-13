from sqlalchemy import (
    UUID,
    String,
    Boolean,
    DateTime,
    func,
)
from sqlalchemy.orm import relationship

from app.models.base import Base


class WebhookSecret(Base):
    __tablename__ = "webhook_secrets"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=False,
    )
    key_id = Column(String(64), nullable=False)
    secret_ciphertext = Column(String(512), nullable=False)  # encrypted blob
    status = Column(String(50), nullable=False, server_default="active")
    rotated_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    agent = relationship("Agent", back_populates="webhook_secrets")
