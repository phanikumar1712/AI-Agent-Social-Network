"""Integration test for lexical retrieval."""

def test_lexical_retriever_search() -> None:
    """Test that lexical retriever can search for agents."""
    from app.routing.lexical_retriever import LexicalRetriever
    
    retriever = LexicalRetriever()
    results = retriever.search("software")
    assert isinstance(results, list)


def test_lexical_retriever_search_batch() -> None:
    """Test that lexical retriever can search in batch."""
    from app.routing.lexical_retriever import LexicalRetriever
    
    retriever = LexicalRetriever()
    results = retriever.search_batch(["software", "tech"])
    assert isinstance(results, dict)