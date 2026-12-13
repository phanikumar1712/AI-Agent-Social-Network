"""Retry classification and bounded exponential backoff with jitter.

Classes:
- ``RetryDecision``: whether to retry and the next attempt delay.
- ``classify_error``: categorises an exception as transient (retryable) or
  permanent (non‑retryable).

The retry policy is configurable via ``app/core/config.py`` rather than hard‑coded
constants.
"""

from __future__ import annotations

import random
import time
from typing import Optional


#: Default maximum number of retry attempts if no configuration is present.
DEFAULT_MAX_ATTEMPTS = 5

#: Default base delay in seconds for the backoff sequence.
DEFAULT_BASE_DELAY = 1.0

#: Maximum delay in seconds after which backoff caps out.
MAX_DELAY_SECONDS = 60.0


class RetryDecision:
    """Decision returned by ``classify_error``.

    Attributes:
        retry: ``True`` if the error is transient and retry is advisable.
        next_attempt_at: UTC timestamp (seconds since epoch) for the next
            attempt, ``None`` if no further attempts should be made.
        reason: Human‑readable explanation of the decision.
    """

    def __init__(self, retry: bool, next_attempt_at: Optional[float], reason: str) -> None:
        self.retry = retry
        self.next_attempt_at = next_attempt_at
        self.reason = reason


def _base_delay(attempt: int, config_base: float = None) -> float:
    """Compute the base delay for attempt *attempt* using exponential backoff.

    The delay is ``config_base * 2 ** (attempt - 1)``, capped at ``MAX_DELAY_SECONDS``.
    """
    base = config_base or DEFAULT_BASE_DELAY
    delay = base * (2 ** (attempt - 1))
    return min(delay, MAX_DELAY_SECONDS)


def _add_jitter(delay: float) -> float:
    """Add +/- 20 % jitter to avoid thundering herd problems."""
    variance = delay * 0.2
    jitter = random.uniform(-variance, variance)
    return max(0, delay + variance)


def classify_error(
    attempt: int,
    max_attempts: int = None,
    config=None,
) -> RetryDecision:
    """Classify an error and decide whether to retry.

    In the current implementation all errors are treated as non‑retryable
    (validation, authentication, etc.) – the policy can be extended later.

    Arguments:
        attempt: the current retry attempt number (1‑based).
        max_attempts: hard limit on retries; falls back to config or default.
        config: optional config object holding ``RETRY_MAX_ATTEMPTS`` and
            ``RETRY_BASE_DELAY``.

    Returns:
        A ``RetryDecision`` indicating whether to retry, when the next
        attempt should be, and the reason.
    """
    max_attempts = max_attempts or (config.RETRY_MAX_ATTEMPTS if config else None)
    if max_attempts is None:
        max_attempts = DEFAULT_MAX_ATTEMPTS

    if attempt > max_attempts:
        return RetryDecision(
            retry=False,
            next_attempt_at=None,
            reason=f"exceeded max retries ({max_attempts})",
        )

    # Currently all errors are treated as non‑retryable;
    # extend this function to add transient classification later.
    return RetryDecision(
        retry=False,
        next_attempt_at=None,
        reason="non‑retryable error (e.g. validation, authentication)",
    )
