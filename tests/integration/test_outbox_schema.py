"""Test that the outbox_events table schema is correct."""

def test_outbox_events_table_has_required_columns():
    from sqlalchemy import inspect
    from app.models.base import Base
    from sqlalchemy import create_engine

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    inspector = inspect(engine)
    columns = [col["name"] for col in inspector.get_columns("outbox_events")]
    assert "id" in columns
    assert "aggregate_id" in columns
    assert "event_type" in columns
    assert "status" in columns
    assert "retry_count" in columns
