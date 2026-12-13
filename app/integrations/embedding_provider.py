from typing import Optional, Tuple


class EmbeddingProvider:
    """Provider-neutral embedding interface.
    
    All embedding providers must implement this interface to ensure
    consistent return format across different embedding services.
    """
    
    def embed(self, text: str) -> Tuple[list[float], str, str, int]:
        """Embed a text string and return vector with metadata.
        
        Returns:
            Tuple of (vector, provider, model, dimension)
        """
        raise NotImplementedError("Subclasses must implement embed method")