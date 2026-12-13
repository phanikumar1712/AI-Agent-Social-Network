"""Test webhook circuit breaker isolation."""

def test_circuit_breaker_closed() -> None:
    """Test circuit breaker starts in closed state."""
    from app.services.webhook_circuit_breaker import CircuitBreaker
    
    cb = CircuitBreaker()
    assert cb.can_execute() is True


def test_circuit_breaker_open_after_failures() -> None:
    """Test circuit breaker opens after threshold failures."""
    from app.services.webhook_circuit_breaker import CircuitBreaker
    
    cb = CircuitBreaker(failure_threshold=3)
    
    cb.record_failure()
    assert cb.state == "closed"  # still below threshold
    
    cb.record_failure()
    cb.record_failure()
    assert cb.state == "open"  # at threshold


def test_circuit_breaker_cooldown() -> None:
    """Test circuit breaker cooldown period."""
    from app.services.webhook_circuit_breaker import CircuitBreaker
    import time
    
    cb = CircuitBreaker(failure_threshold=1, cooldown_seconds=1)
    
    cb.record_failure()
    assert cb.can_execute() is False  # still in cooldown
    
    time.sleep(1.1)  # wait for cooldown
    assert cb.can_execute() is True  # cooldown expired


def test_concurrency_limiter() -> None:
    """Test per-recipient concurrency limits."""
    from app.services.webhook_circuit_breaker import ConcurrencyLimiter
    
    limiter = ConcurrencyLimiter(max_concurrent=2)
    
    assert limiter.can_start("recipient-1") is True
    limiter.record_start("recipient-1")
    assert limiter.can_start("recipient-1") is True  # still under limit
    assert limiter.can_start("recipient-2") is True  # different recipient
    
    limiter.record_start("recipient-1")  # now 2 active for recipient-1 (at limit)
    assert limiter.can_start("recipient-1") is False  # at limit
    limiter.record_complete("recipient-1")  # free up a slot
    assert limiter.can_start("recipient-1") is True  # slot freed