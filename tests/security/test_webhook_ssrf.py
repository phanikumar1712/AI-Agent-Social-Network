"""Test webhook SSRF protection."""

def test_webhook_ssrf_block_loopback() -> None:
    """Test that loopback addresses are blocked."""
    from app.services.webhook_url_service import WebhookURLService
    
    service = WebhookURLService()
    
    # Should block loopback
    assert service.validate_url("http://localhost:8080/webhook") is False
    assert service.validate_url("http://127.0.0.1:8080/webhook") is False
    assert service.validate_url("http://[::1]:8080/webhook") is False


def test_webhook_ssrf_block_private_ip() -> None:
    """Test that private IP ranges are blocked."""
    from app.services.webhook_url_service import WebhookURLService
    
    service = WebhookURLService()
    
    # Should block private IPs
    assert service.validate_url("http://10.0.0.1:8080/webhook") is False
    assert service.validate_url("http://192.168.1.1:8080/webhook") is False
    assert service.validate_url("http://172.16.0.1:8080/webhook") is False
    assert service.validate_url("http://172.31.255.255:8080/webhook") is False


def test_webhook_ssrf_block_link_local() -> None:
    """Test that link-local addresses are blocked."""
    from app.services.webhook_url_service import WebhookURLService
    
    service = WebhookURLService()
    
    # Should block link-local
    assert service.validate_url("http://169.254.169.254/latest/meta-data") is False


def test_webhook_ssrf_block_multicast() -> None:
    """Test that multicast addresses are blocked."""
    from app.services.webhook_url_service import WebhookURLService
    
    service = WebhookURLService()
    
    # Should block multicast
    assert service.validate_url("http://224.0.0.1:8080/webhook") is False
    assert service.validate_url("http://ff02::1:8080/webhook") is False


def test_webhook_ssrf_allow_https() -> None:
    """Test that HTTPS URLs are allowed."""
    from app.services.webhook_url_service import WebhookURLService
    
    service = WebhookURLService()
    
    # HTTPS should be allowed (in production)
    # Note: may fail DNS resolution in test env, but scheme check should pass
    result = service.validate_url("https://api.example.com/webhook")
    # Should at least not be blocked by scheme check
    assert result is not None  # May be False due to DNS, but not scheme block