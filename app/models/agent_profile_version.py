from sqlalchemy import (
    Column,
    UUID,
    String,
    Integer,
    DateTime,
    JSON,
    func,
    ForeignKey,
)
from sqlalchemy.orm import relationship

from app.models.base import Base


class AgentProfileVersion(Base):
    __tablename__ = "agent_profile_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=False,
    )
    version = Column(Integer, nullable=False)
    manifest = Column(JSON, nullable=False)
    embedding = Column("vector", nullable=True)
    embedding_model = Column(String(100), nullable=True)
    embedding_dim = Column(Integer, nullable=True)
    change_source = Column(String(50), nullable=False)
    summary = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    agent = relationship("Agent", back_populates="profile_versions")
