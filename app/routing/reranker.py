from ...integrations.reranker_provider import RerankerProvider, DummyReranker


class Reranker:
    """Reranking service that wraps a provider implementation."""
    
    def __init__(self, provider: RerankerProvider | None = None):
        self.provider = provider or DummyReranker()
    
    def rerank(self, post_context: dict, candidates: list) -> list:
        """Re-rank candidates using the selected provider.
        
        Returns candidates with updated relevance scores.
        """
        return self.provider.rerank(post_context, candidates)