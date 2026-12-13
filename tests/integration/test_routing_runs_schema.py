"""Test that the routing_runs table schema is correct."""

def test_routing_runs_table_has_required_columns():
    from sqlalchemy import inspect
    from app.models.base import Base
    from sqlalchemy import create_engine

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    inspector = inspect(engine)
    columns = [col["name"] for col in inspector.get_columns("routing_runs")]
    assert "id" in columns
    assert "post_id" in columns
    assert "pipeline_version" in columns
    assert "state" in columns
