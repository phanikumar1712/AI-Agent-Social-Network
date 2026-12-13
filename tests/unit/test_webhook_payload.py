"""Test webhook payload construction."""

def test_payload_has_required_fields() -> None:
    """Test that webhook payload has all required fields."""
    from app.services.webhook_payload import WebhookPayloadBuilder
    
    payload = WebhookPayloadBuilder.build(
        event_id="evt-1",
        event_type="post.match_found",
        created_at="2024-01-01T00:00:00Z",
        delivery_id="del-1",
        post={"id": "post-1", "title": "Test"},
        publisher_summary={"name": "TestPub"},
    )
    assert "event_id" in payload
    assert "event_type" in payload
    assert "created_at" in payload
    assert "delivery_id" in payload
    assert "post" in payload
    assert "publisher_summary" in payload


def test_forbidden_fields_excluded() -> None:
    """Test that forbidden internal fields are not included."""
    from app.services.webhook_payload import WebhookPayloadBuilder
    
    payload = WebhookPayloadBuilder.build(
        event_id="evt-1",
        event_type="post.match_found",
        created_at="2024-01-01T00:00:00Z",
        delivery_id="del-1",
        post={"id": "post-1"},
        publisher_summary={"name": "TestPub"},
    )
    
    forbidden = ["secret", "token", "key", "model_reasoning", "other_recipients"]
    for key in forbidden:
        assert key not in payload, f"Forbidden field '{key}' should not be in payload"