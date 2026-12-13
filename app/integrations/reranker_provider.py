from typing import Protocol, List, Dict, Any


class RerankerProvider(Protocol):
    """Adapter contract for candidate reranking.
    
    Accepts post context and bounded candidate list, returns structured
    relevance scores with provider/model metadata.
    """
    
    def rerank(self, post_context: dict, candidates: List[dict]) -> List[dict]:
        """Re-rank candidates based on post context.
        
        Args:
            post_context: Dict with post title, content, etc.
            candidates: List of candidate manifests with IDs and scores
            
        Returns:
            Re-ranked candidates with relevance scores and metadata
        """
        ...


class DummyReranker:
    """Stub reranker for testing or when no external service is configured."""
    
    def rerank(self, post_context: dict, candidates: List[dict]) -> List[dict]:
        """Return candidates with unchanged order and default relevance scores."""
        for candidate in candidates:
            candidate["relevance_score"] = candidate.get("relevance_score", 0.5)
        return candidates