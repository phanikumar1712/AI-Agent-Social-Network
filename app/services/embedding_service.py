from app.integrations.embedding_provider import EmbeddingProvider


class EmbeddingService:
    """Wrapper that uses a provider‑neutral interface.

    The concrete provider is injected at initialization so that fake/stub
    implementations can be used in tests or when the selected provider is
    changed.
    """

    def __init__(self, provider: EmbeddingProvider) -> None:
        self.provider = provider

    def embed(self, text: str) -> dict:
        vector, provider, model, dimension = self.provider.embed(text)
        return {
            "vector": vector,
            "provider": provider,
            "model": model,
            "dimension": dimension,
        }

    def embed_batch(self, texts: list[str]) -> list[dict]:
        results: list[dict] = []
        for text in texts:
            results.append(self.embed(text))
        return results
