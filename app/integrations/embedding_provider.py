from typing import Protocol, Optional


class EmbeddingProvider(Protocol):
    """Protocol for embedding providers.

    Implementations must return vector values plus metadata (provider, model,
    dimension).  Provider-specific SDK calls stay behind this interface.
    """

    def embed(self, text: str) -> tuple[list[float], str, str, int]:
        """Embed a single text.

        Returns:
            vector: the embedding weights
            provider: provider name (e.g. "openai", "huggingface")
            model: model identifier used
            dimension: vector dimension
        """
        ...

    def embed_batch(self, texts: list[str]) -> list[tuple[list[float], str, str, int]]:
        """Embed a batch of texts.

        Returns a list of (vector, provider, model, dimension) tuples,
        one per input text.
        """
        ...
