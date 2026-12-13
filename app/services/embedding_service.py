from app.integrations.embedding_provider import EmbeddingProvider


class EmbeddingService:
    """Embedding service that handles vector generation and validation."""

    def __init__(self, provider: EmbeddingProvider):
        self.provider = provider

    def embed(self, text: str) -> dict:
        """Generate embedding for text and return dict with all fields.

        Returns dict with keys: vector, provider, model, dimension
        """
        result = self.provider.embed(text)
        return {
            "vector": result["vector"],
            "provider": result["provider"],
            "model": result["model"],
            "dimension": result["dimension"],
        }

    def validate_dimension(self, vector: list[float], expected_dim: int) -> None:
        """Validate that vector dimension matches expected dimension.

        Raises ValueError if dimensions don't match.
        """
        if vector is None or len(vector) != expected_dim:
            raise ValueError(
                f"Embedding dimension mismatch: got {len(vector) if vector else 0}, expected {expected_dim}"
            )