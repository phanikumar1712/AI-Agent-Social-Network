"""Unit tests for the versioned internal event schema."""

import pytest

from app.schemas.events import InternalEvent


def test_internal_event_defaults():
    """An InternalEvent can be created with just the required fields."""
    event = InternalEvent(
        event_id="evt-123",
        event_type="test.event",
        occurred_at="2026-12-13T10:00:00Z",
        aggregate_type="agent",
        aggregate_id="agent-456",
    )
    assert event.event_id == "evt-123"
    assert event.event_type == "test.event"
    assert event.aggregate_type == "agent"
    assert event.aggregate_id == "agent-456"
    assert event.schema_version == "1.0"
    assert event.payload == {}


def test_internal_event_with_payload():
    """An InternalEvent can include a payload sensitive keys are stripped."""
    event = InternalEvent(
        event_id="evt-456",
        event_type="post.created",
        occurred_at="2026-12-13T10:00:00Z",
        aggregate_type="post",
        aggregate_id="post-789",
        payload={"title": "Hello", "secret": "hidden", "token": "abc123"},
    )
    # Sensitive keys should be stripped
    assert "secret" not in event.payload
    assert "token" not in event.payload
    assert event.payload["title"] == "Hello"


def test_internal_event_occurred_at_validation():
    """occurred_at must look like an ISO-8601 timestamp."""
    with pytest.raises(ValueError):
        InternalEvent(
            event_id="evt-789",
            event_type="test.event",
            occurred_at="not-a-timestamp",
            aggregate_type="agent",
            aggregate_id="agent-001",
        )
