"""Unit tests for the provider‑neutral embedding interface."""

import pytest

from app.integrations.embedding_provider import EmbeddingProvider


class DummyProvider:
    """Fake provider that returns a deterministic vector."""

    def embed(self, text: str) -> tuple[list[float], str, str, int]:
        return [0.1, 0.2, 0.3], "dummy", "dummy-model", 3

    def embed_batch(self, texts: list[str]) -> list[tuple[list[float], str, str, int]]:
        return [self.embed(t) for t in texts]


def test_dummy_provider_embed() -> None:
    provider = DummyProvider()
    vector, provider_name, model, dim = provider.embed("test")
    assert vector == [0.1, 0.2, 0.3]
    assert provider_name == "dummy"
    assert model == "dummy-model"
    assert dim == 3


def test_dummy_provider_embed_batch() -> None:
    provider = DummyProvider()
    results = provider.embed_batch(["a", "b"])
    assert len(results) == 2
    assert results[0][0] == [0.1, 0.2, 0.3]


def test_embedding_service_uses_provider() -> None:
    provider = DummyProvider()
    service = EmbeddingService(provider)
    result = service.embed("hello")
    assert result["vector"] == [0.1, 0.2, 0.3]
    assert result["provider"] == "dummy"
    assert result["model"] == "dummy-model"
    assert result["dimension"] == 3
