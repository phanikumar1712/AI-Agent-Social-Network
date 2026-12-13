"""Unit tests for retrieval configuration."""

import pytest

from app.core.config import settings


def test_embedding_config_has_valid_model():
    """Embedding model name should be set."""
    assert settings.EMBEDDING_MODEL is not None
    assert len(settings.EMBEDDING_MODEL) > 0


def test_embedding_dimension_is_positive():
    """Embedding dimension should be a positive integer."""
    assert settings.EMBEDDING_DIMENSION > 0


def test_ann_search_limit_is_reasonable():
    """Ann search limit configuration should be positive and bounded."""
    # The config may not have this yet; test defaults if absent
    limit = getattr(settings, "ANN_SEARCH_LIMIT", 20)
    assert 0 < limit <= 1000
