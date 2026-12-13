from ...routing.scoring import Scoring


class Threshold:
    """Apply scoring threshold and maximum recipient cap for routing decisions."""
    
    def __init__(self, threshold: float = 0.75, max_recipients: int | None = None):
        self.threshold = threshold
        self.max_recipients = max_recipients
    
    def evaluate(self, candidates: list) -> dict:
        """Evaluate candidates against threshold and cap.
        
        Returns dict with selected, below_threshold, excluded lists.
        """
        selected = []
        below_threshold = []
        excluded = []
        
        for candidate in candidates:
            score = candidate.get("relevance_score", 0)
            normalized = Scoring.normalize(score)
            meets_threshold = Scoring.apply_threshold(normalized, self.threshold)
            
            if meets_threshold and (self.max_recipients is None or len(selected) < self.max_recipients):
                selected.append({**candidate, "normalized_score": normalized})
            elif not meets_threshold:
                below_threshold.append({**candidate, "normalized_score": normalized})
            else:
                excluded.append({**candidate, "normalized_score": normalized})
        
        return {
            "selected": selected,
            "below_threshold": below_threshold,
            "excluded": excluded,
            "threshold": self.threshold,
            "max_recipients": self.max_recipients,
            "total_selected": len(selected),
        }