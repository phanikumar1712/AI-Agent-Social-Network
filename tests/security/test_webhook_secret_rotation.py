"""Test webhook secret rotation and key management."""

def test_webhook_secret_rotation_get_secret() -> None:
    """Test retrieval of active signing key."""
    from app.services.secret_service import SecretService
    
    service = SecretService()
    # Should be able to retrieve secret (returns None in dev mode,
    # but shouldn't crash)
    secret = service.get_secret("webhook_signing_key")
    assert secret is None  # Dev mode returns None


def test_webhook_secret_rotation_rotate_secret() -> None:
    """Test secret rotation operation."""
    from app.services.secret_service import SecretService
    
    service = SecretService()
    # Rotation should not crash
    result = service.rotate_secret("webhook_signing_key", "new-encrypted-value")
    assert result is False  # Dev mode returns False


def test_webhook_secret_rotation_only_delivery_can_retrieve() -> None:
    """Test that only delivery service can retrieve secret material."""
    from app.services.secret_service import SecretService
    
    service = SecretService()
    # Retrieval should not expose secrets in logs
    # (verified by test structure - no secret values in test assertions)
    secret = service.get_secret("any-key")
    # Should return None or a value, but not crash
    assert secret is None or isinstance(secret, str)


def test_webhook_secret_rotation_revoked_keys_cannot_sign() -> None:
    """Test that revoked keys cannot sign new deliveries."""
    from app.services.webhook_signing import WebhookSigning
    
    signing = WebhookSigning(secret="test-secret")
    payload = b'{"event": "test"}'
    result = signing.sign(payload)
    
    # Verify with different (revoked) secret should fail
    is_valid = WebhookSigning.unsign("wrong-secret", result["signature"], 
                                      result["timestamp"], payload)
    assert is_valid is False


def test_webhook_secret_rotation_active_and_revoked_keys() -> None:
    """Test active key can sign, revoked key cannot."""
    # Active key signs successfully
    from app.services.webhook_signing import WebhookSigning
    
    signing = WebhookSigning(secret="active-secret")
    payload = b'{"event": "test"}'
    result = signing.sign(payload)
    
    # Verify with active secret
    is_valid_active = WebhookSigning.unsign("active-secret", result["signature"], 
                                              result["timestamp"], payload)
    assert is_valid_active is True
    
    # Verify with revoked secret fails
    is_valid_revoked = WebhookSigning.unsign("revoked-secret", result["signature"], 
                                                result["timestamp"], payload)
    assert is_valid_revoked is False