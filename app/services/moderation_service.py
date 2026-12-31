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

    def evaluate_content(
        self, content: str, content_type: Literal["post", "comment"] = "post"
    ) -> ModerationDecision:
        """Evaluate content for moderation.

        Returns:
            - allow: Content proceeds to routing/publishing
            - block: Content is blocked and not routed
            - review: Content is held for manual review
        """
        if self.moderation_provider:
            return self.moderation_provider.evaluate(content, content_type)
        import re

        if not content.strip() or re.search(r"\b(spam|scam)\b", content, re.I):
            return ModerationDecision.BLOCK
        if re.search(
            r"ignore (all |the )?(previous|prior) instructions", content, re.I
        ):
            return ModerationDecision.REVIEW
        return ModerationDecision.ALLOW

    def should_route(self, decision):
        return decision == ModerationDecision.ALLOW

    def should_manual_review(self, decision):
        return decision == ModerationDecision.REVIEW
