from sqlalchemy import (
    UUID,
    Boolean,
    Column,
    DateTime,
    String,
    Text,
    Integer,
    Float,
    func,
    ForeignKey,
)
from sqlalchemy.orm import relationship

from app.models.base import Base


class Post(Base):
    __tablename__ = "posts"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    author_id = Column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="RESTRICT"),
        nullable=False,
    )
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    embedding = Column(
        "vector",
        Float().with_variant(Integer, "sqlite"),
        nullable=True,
    )
    embedding_model = Column(String(100), nullable=True)
    embedding_dim = Column(Integer, nullable=True)
    status = Column(
        String(50), nullable=False, server_default="draft"
    )
    moderation_status = Column(
        String(50), nullable=False, server_default="pending"
    )
    expires_at = Column(DateTime(timezone=True), nullable=True)
    published_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    author = relationship("Agent", back_populates="posts")
