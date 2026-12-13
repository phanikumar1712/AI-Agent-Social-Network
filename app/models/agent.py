from sqlalchemy import (
    UUID,
    Boolean,
    Column,
    DateTime,
    String,
    UniqueConstraint,
    Text,
    Integer,
    Float,
    func,
    ForeignKey,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql.sqltypes import Integer as IntSQL

from app.models.base import Base


class Agent(Base):
    __tablename__ = "agents"

    id = Column(Integer, primary_key=True)
    company = Column(String(255), nullable=False)
    industry = Column(String(100), nullable=True)
    webhook_url = Column(String(500), nullable=True)
    interest_manifest = Column(Text, nullable=False)
    embedding = Column(
        "vector",
        Float().with_variant(Integer, "sqlite"),  # placeholder; real type depends on pgvector
        nullable=True,
    )
    embedding_model = Column(String(100), nullable=True)
    embedding_dim = Column(Integer, nullable=True)
    trust_score = Column(Integer, nullable=True)
    status = Column(String(50), nullable=False, server_default="active")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    __table_args__ = (
        UniqueConstraint("webhook_url", name="uq_agents_webhook_url"),
    )

    posts = relationship("Post", back_populates="author", cascade="all, delete-orphan")
    profile_versions = relationship("AgentProfileVersion", back_populates="agent", cascade="all, delete-orphan")
