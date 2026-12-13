"""Integration test for secret rotation."""

from app.integrations.secret_store import SecretStore
from app.services.secret_service import SecretService


def test_secret_service_get_secret() -> None:
    """Test that secret service can retrieve a secret."""
    store = SecretStore()
    store.set("webhook_secret", "secret-123")
    
    service = SecretService(secret_store=store)
    secret = service.get_secret("webhook_secret")
    assert secret == "secret-123"


def test_secret_service_rotate_secret() -> None:
    """Test that secret service can rotate a secret."""
    store = SecretStore()
    store.set("webhook_secret", "old-secret")
    
    service = SecretService(secret_store=store)
    result = service.rotate_secret("webhook_secret", "new-secret")
    assert result is True
    
    # Verify the secret was rotated
    secret = service.get_secret("webhook_secret")
    assert secret == "new-secret"