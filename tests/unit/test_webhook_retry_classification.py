"""Test webhook retry classification."""

def test_retry_classify_retryable() -> None:
    """Test classification of retryable status codes."""
    from app.services.webhook_retry import WebhookRetry
    
    retry = WebhookRetry()
    
    # 408, 425, 429, 5xx should be retryable
    for code in [408, 425, 429, 500, 502, 503, 504]:
        assert retry.classify(code) == "retryable", f"Code {code} should be retryable"


def test_retry_classify_permanent() -> None:
    """Test classification of permanent status codes."""
    from app.services.webhook_retry import WebhookRetry
    
    retry = WebhookRetry()
    
    # 400, 401, 403, 404 should be permanent
    for code in [400, 401, 403, 404]:
        assert retry.classify(code) == "permanent", f"Code {code} should be permanent"


def test_retry_classify_by_error() -> None:
    """Test classification based on error type."""
    from app.services.webhook_retry import WebhookRetry
    
    retry = WebhookRetry()
    
    # Timeout should be retryable
    assert retry.classify(500, "timeout") == "retryable"
    # Connection reset should be retryable
    assert retry.classify(500, "connection_reset") == "retryable"
    # Validation error should be permanent
    assert retry.classify(400, "validation_error") == "permanent"
    # Auth error should be permanent
    assert retry.classify(401, "auth_error") == "permanent"
    # Authorization error should be permanent
    assert retry.classify(403, "authorization_error") == "permanent"
    # Not found should be permanent
    assert retry.classify(404, "not_found_error") == "permanent"


def test_retry_should_retry() -> None:
    """Test retry decision logic."""
    from app.services.webhook_retry import WebhookRetry
    
    retry = WebhookRetry()
    
    # Should retry within limits
    assert retry.should_retry(1, 3) is True
    assert retry.should_retry(2, 3) is True
    # Should not retry after exhausting
    assert retry.should_retry(3, 3) is False
    assert retry.should_retry(4, 3) is False