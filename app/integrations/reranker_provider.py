"""Provider-neutral reranker protocol."""

from typing import List, Dict, Any


class RerankerProvider:
    """Adapter contract for candidate reranking.
    
    Accepts post context and bounded candidate list,
    returns structured relevance scores plus metadata.
    """
    
    def rerank(
        self,
        post_context: Dict[str, Any],
        candidates: List[Dict[str, Any]],
        top_k: int = 10,
    ) -> List[Dict[str, Any]]:
        """Rerank candidates using the provider's relevance model.
        
        Returns list of candidates with added relevance scores.
        Must respect top_k bound and return empty list if no candidates.
        """
        # Development stub: return candidates unchanged
        return candidates[:top_k]


class DummyReranker(RerankerProvider):
    """Dummy reranker for development and testing."""
    
    def rerank(
        self,
        post_context: Dict[str, Any],
        candidates: List[Dict[str, Any]],
        top_k: int = 10,
    ) -> List[Dict[str, Any]]:
        """Stub rerank that adds dummy relevance scores."""
        for candidate in candidates[:top_k]:
            candidate["relevance_score"] = 0.5
        return candidates[:top_k]