"""Test that the feedback, idempotency and audit tables schema are correct."""

def test_tables_have_required_columns():
    from sqlalchemy import inspect
    from app.models.base import Base
    from sqlalchemy import create_engine

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    inspector = inspect(engine)

    # agent_feedback
    cols = [c["name"] for c in inspector.get_columns("agent_feedback")]
    assert "id" in cols
    assert "agent_id" in cols
    assert "rating" in cols

    # api_idempotency_keys
    cols = [c["name"] for c in inspector.get_columns("api_idempotency_keys")]
    assert "id" in cols
    assert "key" in cols
    assert "owner_type" in cols

    # audit_logs
    cols = [c["name"] for c in inspector.get_columns("audit_logs")]
    assert "id" in cols
    assert "action" in cols
    assert "actor_agent_id" in cols
