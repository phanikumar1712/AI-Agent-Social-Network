from ...routing.eligibility import EligibilityRules


class Scoring:
    """Score transformation from retrieval/reranker outputs into final routing score."""
    
    @staticmethod
    def normalize(score: float) -> float:
        """Normalize a relevance score to a consistent range."""
        return max(0.0, min(1.0, score))
    
    @staticmethod
    def apply_threshold(score: float, threshold: float = 0.75) -> bool:
        """Determine if a score meets the routing threshold."""
        return score >= threshold
    
    @staticmethod
    def apply_notification_preferences(agent: dict, 
                                       min_relevance: float = 0.75) -> bool:
        """Apply recipient notification preferences to eligibility check."""
        # Check if notifications are enabled for the agent
        if not agent.get("notifications_enabled", False):
            return False
        
        # Check minimum relevance preference
        # (Would be combined with threshold check in actual usage)
        return True