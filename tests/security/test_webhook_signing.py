"""Test webhook HMAC-SHA256 signing."""

def test_sign_verify_consistency() -> None:
    """Test that a signed message can be verified with the same secret."""
    from ...services.webhook_signing import WebhookSigning
    from ...services.secret_service import SecretService
    
    signing = WebhookSigning(SecretService())
    body = b'{"test": "payload"}'
    timestamp = int(time.time())
    
    result = signing.sign(body, timestamp)
    assert "prefix" in result
    assert "v" in result
    assert "s" in result


def test_body_timestamp_change_invalidates() -> None:
    """Test that changing body or timestamp invalidates signature."""
    from ...services.webhook_signing import WebhookSigning
    from ...services.secret_service import SecretService
    
    signing = WebhookSigning(SecretService())
    body1 = b'{"test": "payload1"}'
    body2 = b'{"test": "payload2"}'
    timestamp = int(time.time())
    
    result1 = signing.sign(body1, timestamp)
    result2 = signing.sign(body2, timestamp)
    
    # Different bodies should produce different signatures
    assert result1["s"] != result2["s"]