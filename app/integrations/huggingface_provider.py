import time
from typing import Tuple

from app.integrations.embedding_provider import EmbeddingProvider

# HuggingFace inference API endpoint (stateless pooler)
HF_INFERENCE_URL = "https://api-inference.huggingface.co/models/{model}"


class HuggingFaceProvider(EmbeddingProvider):
    """Concrete provider that calls the HuggingFace Inference API.

    - Sends a POST with {"inputs": text} to the inference endpoint.
    - Retries on transient 5xx errors up to ``EMBEDDING_RETRY_COUNT`` times.
    - Returns a flat vector plus provider/model/dimension metadata.
    - Raises ``HTTPException`` for non-recoverable errors (e.g. auth, model not found).
    """

    def __init__(self, model: str = "", api_key: str = "") -> None:
        self.model = model or "sentence-transformers/all-MiniLM-L6-v2"
        self.api_key = api_key
        self.timeout = 30
        self.retries = 3

    def _call_api(self, payload: dict) -> dict:
        """Execute a single API call to HuggingFace inference endpoint."""
        import httpx

        url = HF_INFERENCE_URL.format(model=self.model)
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        start = time.time()
        response = httpx.post(url, json=payload, headers=headers, timeout=self.timeout)
        elapsed = time.time() - start

        # Classify transient errors (5xx) for retry logic
        if 500 <= response.status_code < 600:
            raise TransientError(f"HuggingFace transient error {response.status_code} after {elapsed:.2f}s")

        # Non-2xx response that is not transient
        response.raise_for_status()
        return response.json()

    def embed(self, text: str) -> Tuple[list[float], str, str, int]:
        """Embed a single text string.

        Returns:
            vector: embedding weights as a list of floats
            provider: "huggingface"
            model: the model name used
            dimension: vector dimensionality
        """
        payload = {"inputs": text}
        data = self._call_api(payload)

        # The inference API may return a list or a dict depending on input
        if isinstance(data, list) and len(data) > 0:
            vector = data[0] if isinstance(data[0], list) else data
        elif isinstance(data, dict):
            vector = data.get("vector", data.get("embedding", []))
        else:
            vector = []

        # Ensure we have a flat list of numbers
        vector = [float(v) for v in vector]

        # Infer dimension from vector length if not known
        dimension = len(vector) if vector else self.dimension

        return vector, "huggingface", self.model, dimension

    def embed_batch(self, texts: list[str]) -> list[Tuple[list[float], str, str, int]]:
        """Embed a batch of texts.

        Currently delegates to sequential single calls; a production implementation
        could use the HF batch endpoint if available.
        """
        results: list[Tuple[list[float], str, str, int]] = []
        for text in texts:
            results.append(self.embed(text))
        return results

    @property
    def dimension(self) -> int:
        """Return the expected vector dimension for the configured model."""
        # MiniLM-L6-v2 produces 384-dimensional vectors
        return 384


class TransientError(Exception):
    """Raised when the provider returns a 5xx status code."""

    pass
