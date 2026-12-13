"""Test webhook retry classification."""

def test_retryable_status_codes() -> None:
    """Test that transient status codes are classified as retryable."""
    from ...services.webhook_retry import WebhookRetry
    
    retry = WebhookRetry()
    assert retry.classify(429) == "retryable"
    assert retry.classify(500) == "retryable"
    assert retry.classify(502) == "retryable"
    assert retry.classify(503) == "retryable"
    assert retry.classify(504) == "retryable"


def test_permanent_status_codes() -> None:
    """Test that permanent status codes are classified as permanent."""
    from ...services.webhook_retry import WebhookRetry
    
    retry = WebhookRetry()
    assert retry.classify(400) == "permanent"
    assert retry.classify(401) == "permanent"
    assert retry.classify(403) == "permanent"
    assert retry.classify(404) == "permanent"
    assert retry.classify(408) == "permanent"
    assert retry.classify(425) == "permanent"
    assert retry.classify(428) == "permanent"