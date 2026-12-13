"""Contract test for reranker interface."""

def test_reranker_provider_contract() -> None:
    """Test that reranker provider implements required interface."""
    from app.integrations.reranker_provider import RerankerProvider
    
    # Subclass must implement rerank method
    import inspect
    assert hasattr(RerankerProvider, "rerank")


def test_dummy_reranker_basic() -> None:
    """Test that dummy reranker works correctly."""
    from app.routing.reranker import DummyReranker
    
    reranker = DummyReranker()
    candidates = [{"id": "c1"}, {"id": "c2"}, {"id": "c3"}]
    result = reranker.re_rank({"post": "test"}, candidates, top_k=2)
    assert len(result) == 2
    assert "relevance_score" in result[0]


def test_reranker_provider_dummy() -> None:
    """Test that DummyReranker implements RerankerProvider interface."""
    from app.integrations.reranker_provider import DummyReranker as DR
    from app.integrations.reranker_provider import RerankerProvider
    
    assert issubclass(DR, RerankerProvider)