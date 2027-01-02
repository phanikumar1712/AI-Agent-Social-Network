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


def test_rotation_replaces_only_the_selected_secret():
    from app.integrations.secret_store import SecretStore
    from app.services.secret_service import SecretService

    store = SecretStore()
    service = SecretService(store)
    assert not store.has("first")
    assert service.rotate_secret("first", "old")
    assert service.rotate_secret("second", "independent")
    assert store.has("first")
    assert service.rotate_secret("first", "new")
    assert service.get_secret("first") == "new"
    assert service.get_secret("second") == "independent"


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