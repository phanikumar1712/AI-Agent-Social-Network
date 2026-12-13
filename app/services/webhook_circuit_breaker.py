"""Webhook circuit breaker and concurrency control."""

from typing import Dict, Set


class CircuitBreaker:
    """Circuit breaker for endpoint-level cooldown."""
    
    def __init__(self, failure_threshold: int = 5, cooldown_seconds: int = 60):
        self.failure_threshold = failure_threshold
        self.cooldown_seconds = cooldown_seconds
        self.failure_count: int = 0
        self.last_failure_time: float = 0
        self.state: str = "closed"  # closed, open, half-open
        self._last_success: float = 0
    
    def record_success(self) -> None:
        """Record a successful delivery attempt."""
        self.failure_count = 0
        self._last_success = __import__("time").time()
        self.state = "closed"
    
    def record_failure(self) -> None:
        """Record a failed delivery attempt."""
        self.failure_count += 1
        self.last_failure_time = __import__("time").time()
        if self.failure_count >= self.failure_threshold:
            self.state = "open"
    
    def can_execute(self) -> bool:
        """Check if delivery can be executed."""
        if self.state == "closed":
            return True
        if self.state == "open":
            # Check cooldown
            elapsed = __import__("time").time() - self.last_failure_time
            if elapsed >= self.cooldown_seconds:
                self.state = "half-open"
                return True
            return False
        # half-open: allow one test request
        return True


class ConcurrencyLimiter:
    """Per-recipient concurrency control."""
    
    def __init__(self, max_concurrent: int = 10):
        self.max_concurrent = max_concurrent
        self._active: Dict[str, int] = {}
    
    def can_start(self, recipient_id: str) -> bool:
        """Check if a new delivery can start for recipient."""
        current = self._active.get(recipient_id, 0)
        return current < self.max_concurrent
    
    def record_start(self, recipient_id: str) -> None:
        """Record delivery start for recipient."""
        self._active[recipient_id] = self._active.get(recipient_id, 0) + 1
    
    def record_complete(self, recipient_id: str) -> None:
        """Record delivery completion for recipient."""
        current = self._active.get(recipient_id, 0)
        if current > 0:
            self._active[recipient_id] = current - 1