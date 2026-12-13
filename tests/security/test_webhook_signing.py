"""Test webhook HMAC-SHA256 signing and verification."""

def test_webhook_signing_sign_and_verify() -> None:
    """Test that webhook can be signed and verified."""
    from app.services.webhook_signing import WebhookSigning
    
    signing = WebhookSigning(secret="test-secret")
    payload = b'{"event": "test", "data": {"key": "val"}}'
    
    result = signing.sign(payload)
    assert "signature" in result
    assert "timestamp" in result
    
    # Verify the signature
    from app.services.webhook_signing import WebhookSigning
    is_valid = WebhookSigning.unsign("test-secret", result["signature"], 
                                       result["timestamp"], payload)
    assert is_valid is True


def test_webhook_signing_invalid_secret() -> None:
    """Test that webhook signing fails with wrong secret."""
    from app.services.webhook_signing import WebhookSigning
    
    signing = WebhookSigning(secret="test-secret")
    payload = b'{"event": "test"}'
    result = signing.sign(payload)
    
    # Verify with wrong secret
    is_valid = WebhookSigning.unsign("wrong-secret", result["signature"], 
                                     result["timestamp"], payload)
    assert is_valid is False


def test_webhook_signing_timestamp_rejection() -> None:
    """Test that webhook signing rejects old timestamps."""
    from app.services.webhook_signing import WebhookSigning
    
    signing = WebhookSigning(secret="test-secret")
    payload = b'{"event": "test"}'
    result = signing.sign(payload)
    
    # Verify with old timestamp (25 hours ago)
    is_valid = WebhookSigning.unsign("test-secret", result["signature"], 
                                     result["timestamp"] - 90000, payload)
    assert is_valid is False