"""Webhook retry service with classification and bounded exponential backoff."""

from typing import Optional


class RetryPolicy:
    """Policy governing retry behavior for webhook deliveries."""
    
    def __init__(self, max_attempts: int = 3, base_backoff: float = 1.0, 
                 max_backoff: float = 30.0, jitter: float = 0.1):
        self.max_attempts = max_attempts
        self.base_backoff = base_backoff
        self.max_backoff = max_backoff
        self.jitter = jitter
    
    def should_retry(self, attempt: int, max_attempts: int | None = None) -> bool:
        """Determine if retry should be attempted on this attempt number."""
        limit = max_attempts or self.max_attempts
        return attempt < limit


class WebhookRetry:
    """Retry service for classifying and handling webhook delivery failures."""
    
    def __init__(self, policy: RetryPolicy | None = None):
        self.policy = policy or RetryPolicy()
    
    def classify(self, status_code: int, error: Optional[str] = None) -> str:
        """Classify a webhook response as retryable or permanent.
        
        Retryable: connect/read timeouts, connection resets, 408/425/429/5xx
        Permanent: validation/auth/authorization/not-found responses
        """
        # Retryable status codes
        retryable_codes = {408, 425, 429, 500, 502, 503, 504}
        # Permanent status codes
        permanent_codes = {400, 401, 403, 404}
        
        if status_code in retryable_codes:
            return "retryable"
        if status_code in permanent_codes:
            return "permanent"
        
        # Classify based on error type
        if error:
            if error in ("timeout", "connection_reset"):
                return "retryable"
            if error in ("validation_error", "auth_error", "authorization_error", "not_found_error"):
                return "permanent"
        
        # Default: retryable for server errors
        if 500 <= status_code < 600:
            return "retryable"
        
        return "permanent"
    
    def should_retry(self, attempt: int, max_attempts: int | None = None) -> bool:
        """Determine if retry should be attempted."""
        return self.policy.should_retry(attempt, max_attempts)