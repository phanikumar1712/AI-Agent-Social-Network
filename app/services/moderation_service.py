"""Moderation service for posts and comments."""

from typing import Optional, Literal


class ModerationDecision:
    """Decision state for moderation."""
    
    ALLOW: Literal["allow"] = "allow"
    BLOCK: Literal["block"] = "block"
    REVIEW: Literal["review"] = "review"


class ModerationService:
    """Service for moderating posts and comments."""
    
    def __init__(self, moderation_provider=None):
        self.moderation_provider = moderation_provider
    
    def evaluate_content(self, content: str, content_type: Literal["post", "comment"] = "post") -> ModerationDecision:
        """Evaluate content for moderation.
        
        Returns:
            - allow: Content proceeds to routing/publishing
            - block: Content is blocked and not routed
            - review: Content is held for manual review
        """
        # Default: allow content (simple policy)
        # In production, this would call a moderation provider
        if self.moderation_provider:
            return self.moderation_provider.evaluate(content, content_type)
        
        # Default policy: allow all content
        return ModerationDecision.ALLOW
    
    def should_route(self, decision: ModerationDecision) -> bool:
        """Check if content should be routed based on moderation decision."""
        return decision == ModerationDecision.ALLOW
    
    def should_manual_review(self, decision: ModerationDecision) -> bool:
        """Check if content requires manual review."""
        return decision == ModerationDecision.REVIEW