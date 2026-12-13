"""Moderation worker for background processing."""

from app.services.moderation_service import ModerationService, ModerationDecision


class ModerationWorker:
    """Worker that processes moderation decisions."""
    
    def __init__(self, moderation_service: ModerationService | None = None):
        self.moderation_service = moderation_service or ModerationService()
    
    def process(self, content: str, content_type: str = "post") -> dict:
        """Process content through moderation pipeline.
        
        Returns dict with moderation decision and next steps.
        """
        # Evaluate content
        decision = self.moderation_service.evaluate_content(content, content_type)
        
        # Determine next steps
        result = {
            "decision": decision,
            "should_route": self.moderation_service.should_route(decision),
            "requires_manual_review": self.moderation_service.should_manual_review(decision),
            "content_type": content_type,
        }
        
        # If blocked, include reason
        if not self.moderation_service.should_route(decision):
            result["reason"] = "content_blocked_by_moderation"
        
        # If under review, include hold status
        if self.moderation_service.should_manual_review(decision):
            result["hold_status"] = "pending_review"
        
        return result