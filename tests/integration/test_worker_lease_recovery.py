"""Integration tests for the worker lease recovery logic."""

import pytest
import time

from app.repositories.outbox import create_outbox_event, mark_failed
from app.workers.recovery_worker import scan_and_recover_orphan_leases


def test_recovery_scans_processing_events(test_client, db_session):
    """Recovery worker should find and reset processing events older than the lease."""
    # Create an event in 'processing' status with an old timestamp
    event = create_outbox_event(
        db_session,
        aggregate_id="agent-1",
        event_type="test.event",
        payload={"key": "value"},
    )
    # Manually set status to processing and old updated_at
    from sqlalchemy import update as sa_update
    from sqlalchemy import func as sa_func

    cutoff = time.time() - 300  # 5 minutes ago
    sa_update(OutboxEvent).where(OutboxEvent.id == event.id).values(
        status="processing",
        updated_at=sa_func.now() - 300,  # old timestamp
    ).execution_options(synchronize_session="fetch")
    db_session.commit()

    # Run recovery
    summary = scan_and_recover_orphan_leases(db_session)
    assert summary["recovered"] >= 1


def test_recovery_skips_recent_processing(test_client, db_session):
    """Recovery worker should skip processing events within the lease timeout."""
    event = create_outbox_event(
        db_session,
        aggregate_id="agent-1",
        event_type="test.event",
        payload={"key": "value"},
    )

    # Set status to processing but with a recent timestamp (within lease)
    from sqlalchemy import update as sa_update
    sa_update(OutboxEvent).where(OutboxEvent.id == event.id).values(
        status="processing",
        updated_at=time.time(),  # recent
    ).execution_options(synchronize_session="fetch")
    db_session.commit()

    # Run recovery
    summary = scan_and_recover_orphan_leases(db_session)
    assert summary["recovered"] == 0
