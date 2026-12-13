"""Routing scoring normalization and threshold application."""

from typing import Dict, Any, List


class ScoringNormalizer:
    """Normalize and apply thresholds to routing scores."""
    
    def __init__(self, threshold: float = 0.5, max_recipients: int | None = None):
        self.threshold = threshold
        self.max_recipients = max_recipients
    
    @staticmethod
    def apply_notification_preferences(agent: Dict[str, Any]) -> bool:
        """Check if agent has notification preferences enabled.
        
        Returns True if notifications are enabled and agent is eligible.
        """
        return agent.get("notifications_enabled", False)
    
    def normalize(self, scores: List[float]) -> List[float]:
        """Normalize scores to a consistent scale.
        
        Applies min-max normalization or other standard scaling.
        """
        if not scores:
            return []
        
        min_score = min(scores)
        max_score = max(scores)
        
        if min_score == max_score:
            return [0.5 for _ in scores]
        
        return [(s - min_score) / (max_score - min_score) for s in scores]
    
    def apply_threshold(self, scores: List[float]) -> List[bool]:
        """Apply threshold to determine which candidates pass.
        
        Returns boolean list indicating which candidates exceed the threshold.
        """
        return [s >= self.threshold for s in scores]
    
    def select_candidates(
        self,
        scores: List[float],
        candidate_ids: List[str],
    ) -> Dict[str, Any]:
        """Select candidates that pass threshold and respect max_recipients.
        
        Returns dict with selected candidates and exclusion info.
        """
        passes = self.apply_threshold(scores)
        
        selected = {
            candidate_id: score
            for candidate_id, score in zip(candidate_ids, scores)
            if passes[list(zip(candidate_ids, scores)).index((candidate_id, score))]
        }
        
        if self.max_recipients is not None:
            # Sort by score descending and limit
            sorted_candidates = sorted(
                zip(candidate_ids, scores), key=lambda x: x[1], reverse=True
            )
            selected = {
                candidate_id: score
                for candidate_id, score in sorted_candidates[:self.max_recipients]
                if score >= self.threshold
            }
        
        return {
            "selected": selected,
            "excluded_count": len(candidate_ids) - len(selected),
        }


class Scoring(ScoringNormalizer):
    """Alias for ScoringNormalizer for backward compatibility."""
    
    pass