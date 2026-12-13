from typing import Dict, Any


class Scoring:
    """Score transformation from retrieval/reranker outputs into final routing score."""
    
    @staticmethod
    def normalize(score: float) -> float:
        """Normalize a relevance score to a consistent range.
        
        Args:
            score: Raw relevance score from retrieval or reranker
            
        Returns:
            Normalized score in [0, 1] range
        """
        return max(0.0, min(1.0, score))
    
    @staticmethod
    def apply_threshold(score: float, threshold: float = 0.75) -> bool:
        """Determine if a score meets the routing threshold.
        
        Args:
            score: Normalized relevance score
            threshold: Configurable threshold (default 0.75, documented as starting config)
            
        Returns:
            True if score meets or exceeds threshold
        """
        return score >= threshold