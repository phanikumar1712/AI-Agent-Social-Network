"""Test webhook attempt history recording."""

def test_attempt_recorded_with_unique_number() -> None:
    """Test that each attempt is retained with a unique number."""
    from ...repositories.deliveries import DeliveriesRepository
    from ...models.delivery import Delivery
    
    repo = DeliveriesRepository()
    delivery = Delivery(id="del-1", event_id="evt-1", recipient_id="agent-1", endpoint="https://example.com")
    
    repo.record_attempt("del-1", 1, 200, "success", None, "200 OK")
    repo.record_attempt("del-1", 2, 500, "error", "ServerError", "500 Internal")
    
    assert len(delivery.attempts) == 2
    assert delivery.attempts[0]["attempt_number"] == 1
    assert delivery.attempts[1]["attempt_number"] == 2


def test_sensitive_fields_omitted() -> None:
    """Test that sensitive fields are omitted from attempt records."""
    from ...repositories.deliveries import DeliveriesRepository
    from ...models.delivery import Delivery
    
    repo = DeliveriesRepository()
    delivery = Delivery(id="del-1", event_id="evt-1", recipient_id="agent-1", endpoint="https://example.com")
    
    repo.record_attempt("del-1", 1, 200, "success", None, "authorization=secret123")
    
    # Sensitive fields should be omitted from response_excerpt
    assert "secret" not in delivery.attempts[0]["response_excerpt"].lower()
    assert "token" not in delivery.attempts[0]["response_excerpt"].lower()