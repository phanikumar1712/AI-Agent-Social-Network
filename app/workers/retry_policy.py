from app.core.config import RetrievalConfig


class RetryPolicy:
    """Classify errors and define retry behavior with bounded exponential backoff."""
    
    def __init__(self, config: RetrievalConfig | None = None):
        self.config = config or RetrievalConfig()
    
    def classify(self, error: Exception) -> str:
        """Classify an error as transient or permanent.

        Returns 'transient' for retryable errors, 'permanent' otherwise.
        """
        error_name = type(error).__name__.lower()

        transient_keywords = ["timeout", "connection", "rate", "temporary", "exception"]
        if any(kw in error_name for kw in transient_keywords):
            return "transient"

        return "permanent"
    
    def next_attempt_time(self, attempt: int) -> float:
        """Calculate next attempt time using bounded exponential backoff with jitter."""
        import time
        import random
        
        base = 2 ** attempt
        jitter = random.uniform(0, 1)
        delay = min(base + jitter, self.config.max_candidate_limit or 60)
        return time.time() + delay