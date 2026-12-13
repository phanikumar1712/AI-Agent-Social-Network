from ...core.config import RetrievalConfig


class WebhookRetry:
    """Classify webhook responses and define retry behavior."""
    
    def __init__(self, config: RetrievalConfig | None = None):
        self.config = config or RetrievalConfig()
    
    def classify(self, status_code: int, error_type: str | None = None) -> str:
        """Classify a webhook response as retryable or permanent.
        
        Returns 'retryable' or 'permanent'.
        """
        # Transient errors: connect/read timeouts, 429, 5xx
        retryable_codes = {429, 500, 502, 503, 504}
        permanent_codes = {400, 401, 403, 404, 408, 425, 428}
        
        if status_code in retryable_codes:
            return "retryable"
        if status_code in permanent_codes:
            return "permanent"
        
        # Error type keyword matching
        transient_keywords = ["timeout", "reset", "connection"]
        permanent_keywords = ["validation", "auth", "authorization", "not found"]
        
        if error_type and any(kw in error_type.lower() for kw in transient_keywords):
            return "retryable"
        if error_type and any(kw in error_type.lower() for kw in permanent_keywords):
            return "permanent"
        
        # Default: retry for status >= 500, permanent for < 500
        if status_code >= 500:
            return "retryable"
        return "permanent"