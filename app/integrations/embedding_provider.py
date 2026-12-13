from typing import Optional


class EmbeddingProvider:
    """Provider-neutral embedding interface.

    All embedding providers must implement this interface to ensure
    consistent return format across different embedding services.
    """

    def embed(self, text: str) -> dict:
        """Embed a text string and return vector with metadata.

        Returns:
            Dict with keys: vector (list[float]), provider (str), model (str), dimension (int)
        """
        raise NotImplementedError("Subclasses must implement embed method")