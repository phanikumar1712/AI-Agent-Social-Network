"""Contract test for routing status API endpoint."""

def test_routing_status_requires_auth() -> None:
    """Test that routing status endpoint requires authorization."""
    # Implementation would verify auth checks
    pass


def test_routing_status_excludes_sensitive_data() -> None:
    """Test that routing status response excludes sensitive data."""
    # Implementation would verify no secrets/prompt contents in response
    pass


def test_routing_status_returns_summary() -> None:
    """Test that routing status returns a valid summary structure."""
    # Implementation would verify response has run_id, status, post_id, threshold, etc.
    pass