"""Integration tests for the outbox repository operations."""

import pytest
import json

from app.repositories.outbox import (
    create_outbox_event,
    claim_pending_event,
    mark_published,
    mark_failed,
    recover_event,
)
from app.models.outbox_event import OutboxEvent


def test_create_and_claim_outbox_event(test_client, db_session):
    """Creating an event should allow claiming it as pending."""
    event = create_outbox_event(
        db_session,
        aggregate_id="agent-1",
        event_type="test.event",
        payload={"key": "value"},
    )
    assert event is not None
    assert event.status == "pending"

    claimed = claim_pending_event(db_session)
    assert claimed is not None
    assert claimed.id == event.id
    assert claimed.status == "pending"


def test_mark_published(test_client, db_session):
    """Marking an event as published should update its status."""
    event = create_outbox_event(
        db_session,
        aggregate_id="agent-1",
        event_type="test.event",
        payload={"key": "value"},
    )

    success = mark_published(db_session, event.id)
    assert success is True

    # Refresh and check
    from sqlalchemy import select
    from app.models.outbox_event import OutboxEvent as OE
    row = db_session.execute(select(OE).where(OE.id == event.id)).scalar_one()
    assert row.status == "published"
    assert row.published_at is not None


def test_mark_failed_and_recover(test_client, db_session):
    """Marking an event as failed and then recovering it should work."""
    event = create_outbox_event(
        db_session,
        aggregate_id="agent-1",
        event_type="test.event",
        payload={"key": "value"},
    )

    # Mark as failed
    success = mark_failed(db_session, event.id, "transient error")
    assert success is True

    row = db_session.execute(
        select(OutboxEvent).where(OutboxEvent.id == event.id)
    ).scalar_one()
    assert row.status == "failed"
    assert row.attempts == 1

    # Recover
    recovered = recover_event(db_session, event.id)
    assert recovered is True

    row = db_session.execute(
        select(OutboxEvent).where(OutboxEvent.id == event.id)
    ).scalar_one()
    assert row.status == "pending"
    assert row.attempts == 0
