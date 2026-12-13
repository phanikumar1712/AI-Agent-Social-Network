"""Test internal event schema validation."""

def test_internal_event_creates_valid() -> None:
    """Test that InternalEvent creates with valid data."""
    from app.schemas.events import InternalEvent
    
    data = {
        "event_id": "ev-001",
        "event_type": "post.created",
        "occurred_at": "2024-01-01T00:00:00",
        "aggregate_type": "post",
        "aggregate_id": "p1",
    }
    obj = InternalEvent(**data)
    assert obj.event_type == "post.created"


def test_internal_event_has_schema_version() -> None:
    """Test that InternalEvent has default schema version."""
    from app.schemas.events import InternalEvent
    
    data = {
        "event_id": "ev-002",
        "event_type": "post.published",
        "occurred_at": "2024-01-01T00:00:00",
        "aggregate_type": "post",
        "aggregate_id": "p2",
    }
    obj = InternalEvent(**data)
    assert obj.schema_version == "1.0"