"""Post model with moderation support."""

from typing import Optional, Literal
from datetime import datetime


class Post:
    """Post model with moderation fields."""
    
    def __init__(
        self,
        post_id: str,
        title: str,
        content: str,
        publisher_id: str,
        created_at: Optional[datetime] = None,
        moderation_decision: Optional[Literal["allow", "block", "review"]] = None,
        moderation_reason: Optional[str] = None,
    ):
        self.post_id = post_id
        self.title = title
        self.content = content
        self.publisher_id = publisher_id
        self.created_at = created_at or datetime.utcnow()
        self.moderation_decision = moderation_decision
        self.moderation_reason = moderation_reason
    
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