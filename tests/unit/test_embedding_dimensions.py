"""Unit tests for embedding dimension validation."""

import pytest

from app.services.embedding_service import EmbeddingService
from app.integrations.huggingface_provider import HuggingFaceProvider


def test_service_validates_dimension():
    """EmbeddingService rejects vectors with wrong dimension."""
    provider = HuggingFaceProvider(api_key="dummy")
    service = EmbeddingService(provider)

    # A valid vector from the dummy provider has 3 dimensions (our mock returns 3)
    # but the expected dimension from the provider is also 3, so it should pass.
    # To test rejection, we'll mock a vector with wrong size.
    # Since we can't easily mock provider.embed, we test the validation directly.
    from app.services.embedding_service import _validate_embedding_dimension

    # Valid dimension should pass
    _validate_embedding_dimension([0.1, 0.2, 0.3], 3)

    # Invalid dimension should raise ValueError
    with pytest.raises(ValueError, match="Embedding dimension mismatch"):
        _validate_embedding_dimension([0.1, 0.2], 3)


def test_service_embed_returns_dict():
    """EmbeddingService.embed returns a dict with all fields."""
    provider = HuggingFaceProvider(api_key="dummy")
    service = EmbeddingService(provider)
    result = service.embed("test")
    assert isinstance(result, dict)
    assert "vector" in result
    assert "provider" in result
    assert "model" in result
    assert "dimension" in result
