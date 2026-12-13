"""Unit tests for the provider‑neutral embedding interface."""

import pytest

from app.integrations.embedding_provider import EmbeddingProvider
from app.services.embedding_service import EmbeddingService


class DummyProvider:
    """Fake provider that returns a deterministic vector."""

    def embed(self, text: str) -> dict:
        return {"vector": [0.1, 0.2, 0.3], "provider": "dummy", "model": "dummy-model", "dimension": 3}

    def embed_batch(self, texts: list[str]) -> list[dict]:
        return [{"vector": [0.1, 0.2, 0.3], "provider": "dummy", "model": "dummy-model", "dimension": 3} for _ in texts]


def test_dummy_provider_embed() -> None:
    provider = DummyProvider()
    result = provider.embed("test")
    assert result["vector"] == [0.1, 0.2, 0.3]
    assert result["provider"] == "dummy"
    assert result["model"] == "dummy-model"
    assert result["dimension"] == 3


def test_dummy_provider_embed_batch() -> None:
    provider = DummyProvider()
    results = provider.embed_batch(["a", "b"])
    assert len(results) == 2
    assert results[0]["vector"] == [0.1, 0.2, 0.3]


def test_embedding_service_uses_provider() -> None:
    provider = DummyProvider()
    service = EmbeddingService(provider)
    result = service.embed("hello")
    assert result["vector"] == [0.1, 0.2, 0.3]
    assert result["provider"] == "dummy"
    assert result["model"] == "dummy-model"
    assert result["dimension"] == 3
