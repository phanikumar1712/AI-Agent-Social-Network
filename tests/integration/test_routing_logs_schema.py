"""Test that the routing_logs table schema is correct."""

def test_routing_logs_table_has_required_columns():
    from sqlalchemy import inspect
    from app.models.base import Base
    from sqlalchemy import create_engine

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    inspector = inspect(engine)
    columns = [col["name"] for col in inspector.get_columns("routing_logs")]
    assert "id" in columns
    assert "run_id" in columns
    assert "target_agent_id" in columns
    assert "decision_state" in columns
