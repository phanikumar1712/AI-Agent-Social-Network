from sqlalchemy import (
    UUID,
    String,
    Boolean,
    JSON,
    DateTime,
    func,
)
from sqlalchemy.orm import relationship

from app.models.base import Base


class AgentPreference(Base):
    __tablename__ = "agent_preferences"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    # notification preferences: which channels/recipients are allowed
    allowed_channels = Column(JSON, nullable=False, server_default="[]")
    # threshold for routing scores
    routing_score_threshold = Column(Integer, nullable=True, server_default="0.5")
    # created/updated timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    agent = relationship("Agent", back_populates="preference")
