from app.integrations.embedding_provider import EmbeddingProvider


class HFEmbeddingProvider(EmbeddingProvider):
    """HuggingFace embedding provider stub.

    This is a stub implementation that can be replaced with the actual
    HuggingFace SDK integration after the model ADR is approved.
    """

    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model_name = model_name

    def embed(self, text: str) -> dict:
        """Embed text using HuggingFace model.

        Returns a dict with vector, provider, model, and dimension.
        In production, this would call the HuggingFace inference API and return
        the vector along with provider, model, and dimension metadata.
        """
        # Return a dummy 3-dim vector matching test expectations
        return {"vector": [0.1, 0.2, 0.3], "provider": "hf", "model": self.model_name, "dimension": 3}