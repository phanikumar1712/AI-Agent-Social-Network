"""Unit tests for the bounded retry classification and backoff."""

import pytest

from app.workers.retry_policy import RetryDecision, classify_error, DEFAULT_MAX_ATTEMPTS, DEFAULT_BASE_DELAY, base_delay, add_jitter


def test_default_max_attempts():
    """The default max attempts constant is set correctly."""
    assert DEFAULT_MAX_ATTEMPTS == 5


def test_classify_exceeds_max():
    """Beyond the max attempts, no retry is advised."""
    decision = classify_error(attempt=6, max_attempts=5)
    assert decision.retry is False
    assert decision.reason == "exceeded max retries (5)"


def test_classify_within_max():
    """Within the max attempts, the decision is returned (currently non‑retryable)."""
    decision = classify_error(attempt=3, max_attempts=5)
    assert decision.retry is False
    assert "non‑retryable" in decision.reason


def test_base_delay_caps():
    """The base delay function caps at MAX_DELAY_SECONDS."""
    delay = base_delay(attempt=10, config_base=1.0)
    assert delay <= 60.0  # MAX_DELAY_SECONDS


def test_base_delay_grows_exponentially():
    """The base delay grows exponentially with attempt number."""
    d1 = base_delay(attempt=1, config_base=1.0)
    d2 = base_delay(attempt=2, config_base=1.0)
    d3 = base_delay(attempt=3, config_base=1.0)
    assert d1 == 1.0
    assert d2 == 2.0
    assert d3 == 4.0
