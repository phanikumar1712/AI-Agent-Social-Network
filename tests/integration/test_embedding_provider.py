"""Integration tests for the HuggingFace embedding provider."""

import pytest

from app.integrations.huggingface_provider import HuggingFaceProvider, TransientError


def test_hf_provider_embed_returns_vector():
    """A HuggingFaceProvider can embed a single text and return a vector."""
    provider = HuggingFaceProvider(api_key="dummy-key")
    vector, prov, model, dim = provider.embed("test sentence")
    assert isinstance(vector, list)
    assert len(vector) > 0
    assert prov == "huggingface"
    assert model == "sentence-transformers/all-MiniLM-L6-v2"
    assert dim == 384


def test_hf_provider_embed_batch():
    """embed_batch returns one result per input text."""
    provider = HuggingFaceProvider(api_key="dummy-key")
    results = provider.embed_batch(["hello", "world"])
    assert len(results) == 2
    vector, prov, model, dim = results[0]
    assert dim == 384


@pytest.fixture(autouse=True)
def fake_transport(monkeypatch):
    import httpx
    monkeypatch.setattr(httpx, "post", lambda url, **kw: httpx.Response(
        200, json=[0.1] * 384, request=httpx.Request("POST", url)))


def test_hf_provider_transient_error_classification(monkeypatch):
    import httpx
    monkeypatch.setattr(httpx, "post", lambda *a, **kw: httpx.Response(503))
    with pytest.raises(TransientError):
        HuggingFaceProvider().embed("temporary failure")
