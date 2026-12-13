"""Reranker wrapper for Stage 2 candidate re-ranking."""

from typing import Dict, Any, List

from app.integrations.reranker_provider import RerankerProvider


class Reranker:
    """Wrapper that uses a RerankerProvider to re-rank candidates."""

    def __init__(self, provider: RerankerProvider | None = None):
        self.provider = provider or DummyReranker()

    def re_rank(
        self,
        post_context: Dict[str, Any],
        candidates: List[Dict[str, Any]],
        top_k: int = 10,
    ) -> List[Dict[str, Any]]:
        """Re-rank candidates using the configured provider.

        Returns top_k candidates with relevance scores added.
        """
        return self.provider.rerank(post_context, candidates, top_k)


class DummyReranker:
    """Fallback dummy reranker when no provider is configured."""

    def rerank(
        self,
        post_context: Dict[str, Any],
        candidates: List[Dict[str, Any]],
        top_k: int = 10,
    ) -> List[Dict[str, Any]]:
        """Return candidates unchanged with dummy scores."""
        for candidate in candidates[:top_k]:
            candidate["relevance_score"] = 0.5
        return candidates[:top_k]