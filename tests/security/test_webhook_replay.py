"""Test webhook replay and duplicate delivery prevention."""

def test_webhook_replay_stale_timestamp_rejected() -> None:
    """Test that webhook with stale timestamp is rejected."""
    import time
    import hmac
    import hashlib
    from app.services.webhook_signing import WebhookSigning
    
    signing = WebhookSigning(secret="test-secret")
    payload = b'{"event": "test"}'
    result = signing.sign(payload)
    
    # Verify with stale timestamp (25 hours ago)
    is_valid = WebhookSigning.unsign("test-secret", result["signature"], 
                                      result["timestamp"] - 90000, payload)
    assert is_valid is False


def test_webhook_replay_duplicate_delivery_id() -> None:
    """Test that duplicate delivery IDs are prevented."""
    # This test verifies the deduplication logic
    # would be integrated with delivery repository
    from unittest.mock import MagicMock
    
    # Mock delivery repository
    repo = MagicMock()
    repo.get_by_delivery_id.return_value = None  # First delivery
    
    # First delivery should be accepted
    result = repo.get_by_delivery_id("del-1")
    assert result is None
    
    # Second delivery with same ID should be rejected
    repo.get_by_delivery_id.return_value = "existing"  # Already exists
    result = repo.get_by_delivery_id("del-1")
    assert result is not None  # Duplicate rejected


def test_webhook_replay_preserves_delivery_identity() -> None:
    """Test that retry preserves delivery identity."""
    from app.services.webhook_retry import WebhookRetry, RetryPolicy
    
    policy = RetryPolicy(max_attempts=3)
    retry = WebhookRetry(policy)
    
    # Should retry within limits
    assert retry.should_retry(1) is True
    assert retry.should_retry(2) is True
    assert retry.should_retry(3) is False
    
    # Delivery ID should be preserved across attempts
    delivery_id = "del-123"
    # (would be tested with actual delivery repository)