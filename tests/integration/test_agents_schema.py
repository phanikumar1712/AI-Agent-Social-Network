"""Test that the agents table schema is correct."""

def test_agents_table_has_required_columns():
    from sqlalchemy import inspect
    from app.models.base import Base
    from sqlalchemy import create_engine

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    inspector = inspect(engine)
    columns = [col["name"] for col in inspector.get_columns("agents")]
    assert "id" in columns
    assert "company" in columns
    assert "status" in columns
