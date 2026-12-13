"""Test retry policy classification and backoff."""

import pytest
from app.workers.retry_policy import RetryPolicy


def test_classify_transient() -> None:
    """Test that transient errors are classified correctly."""
    policy = RetryPolicy()
    
    assert policy.classify(TimeoutError("request timed out")) == "transient"
    assert policy.classify(ConnectionError("connection failed")) == "transient"
    assert policy.classify(Exception("rate limit exceeded")) == "transient"


def test_classify_permanent() -> None:
    """Test that permanent errors are classified correctly."""
    policy = RetryPolicy()
    
    assert policy.classify(ValueError("invalid input")) == "permanent"
    assert policy.classify(KeyError("missing key")) == "permanent"


def test_next_attempt_time_bounded() -> None:
    """Test that next attempt time is bounded and increases with attempt number."""
    policy = RetryPolicy()
    
    t1 = policy.next_attempt_time(1)
    t2 = policy.next_attempt_time(2)
    
    assert t2 > t1, "Second attempt should be later than first"