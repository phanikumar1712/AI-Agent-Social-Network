from app.integrations.embedding_provider import EmbeddingProvider


class EmbeddingService:
    """Wrapper that uses a provider‑neutral interface.

    The concrete provider is injected at initialization so that fake/stub
    implementations can be used in tests or when the selected provider is
    changed.

    Validation:
    - Embedding vectors must match the configured dimension.
    - Model metadata is preserved and stored alongside the vector.
    """

    def __init__(self, provider: EmbeddingProvider) -> None:
        self.provider = provider

    def _validate_dimension(self, vector: list[float], expected: int) -> None:
        if vector is None or len(vector) != expected:
            raise ValueError(
                f"Embedding dimension mismatch: got {len(vector) if vector else 0}, expected {expected}"
            )

    def embed(self, text: str) -> dict:
        result = self.provider.embed(text)
        vector = result["vector"]
        dimension = result["dimension"]
        model = result["model"]
        provider = result["provider"]

        # Validate that the returned vector matches the expected dimension
        self._validate_dimension(vector, dimension)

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
