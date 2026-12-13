"""Retry policy with exponential backoff and jitter."""

import time
import random
from typing import Callable, Any


class RetryPolicy:
    """Retry policy with exponential backoff and jitter."""
    
    def __init__(
        self,
        base_delay: float = 1.0,
        max_delay: float = 60.0,
        exponent: float = 2.0,
        jitter: bool = True,
    ):
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.exponent = exponent
        self.jitter = jitter
    
    def classify(self, exception: Exception) -> str:
        """Classify an exception as transient or permanent."""
        transient_types = (TimeoutError, ConnectionError, OSError)
        permanent_types = (ValueError, KeyError, TypeError)
        
        if isinstance(exception, transient_types):
            return "transient"
        if isinstance(exception, permanent_types):
            return "permanent"
        # Default: transient for unknown exceptions
        return "transient"
    
    def next_attempt_time(self, attempt: int) -> float:
        """Calculate the next attempt time using exponential backoff.
        
        Returns the delay in seconds for the given attempt number.
        The delay increases exponentially with the attempt number.
        """
        delay = self.base_delay * (self.exponent ** (attempt - 1))
        delay = min(delay, self.max_delay)
        
        if self.jitter:
            # Add random jitter between 0 and 25% of delay
            jitter_amount = delay * 0.25
            delay += random.uniform(0, jitter_amount)
        
        return delay
    
    def should_retry(self, attempt: int, max_attempts: int) -> bool:
        """Determine if retry should be attempted."""
        return attempt < max_attempts