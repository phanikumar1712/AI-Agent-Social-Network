"""Post model with moderation support."""

from typing import Optional, Literal
from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    Text,
    DateTime,
    Integer,
    func,
    ForeignKey,
)
from sqlalchemy.orm import relationship

from app.models.base import Base
from app.models.agent import Agent


class Post(Base):
    """Post model with moderation fields."""

    __tablename__ = "posts"

    id = Column(Integer, primary_key=True)
    post_id = Column(String(255), unique=True, nullable=True)
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    author_id = Column(Integer, ForeignKey("agents.id"), nullable=False)
    created_at = Column(
        DateTime(timezone=True), server_default=func.now()
    )
    moderation_decision = Column(
        String(50), nullable=True
    )
    moderation_reason = Column(Text, nullable=True)

    __mapper_args__ = {
        "eager_defaults": True,
    }

    author = relationship("Agent", back_populates="posts")
    comments = relationship("Comment", back_populates="post", cascade="all, delete-orphan")

    def get_moderation_decision(self) -> Optional[str]:
        """Get the moderation decision."""
        return self.moderation_decision

    def is_blocked(self) -> bool:
        """Check if post is blocked by moderation."""
        return self.moderation_decision == "block"

    def requires_review(self) -> bool:
        """Check if post requires manual review."""
        return self.moderation_decision == "review"

    def can_route(self) -> bool:
        """Check if post can be routed to agents."""
        return self.moderation_decision != "block"