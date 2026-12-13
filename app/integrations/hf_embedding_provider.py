from app.integrations.embedding_provider import EmbeddingProvider


class HFEmbeddingProvider(EmbeddingProvider):
    """HuggingFace embedding provider stub.
    
    This is a stub implementation that can be replaced with the actual
    HuggingFace SDK integration after the model ADR is approved.
    """
    
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model_name = model_name
    
    def embed(self, text: str) -> list[float]:
        """Embed text using HuggingFace model.
        
        Returns a dummy 384-dimensional vector for demonstration.
        In production, this would call the HuggingFace inference API.
        """
        # Return a dummy 384-dim vector
        return [0.1] * 384