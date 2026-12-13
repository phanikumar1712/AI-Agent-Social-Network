"""Test that the agent_profile_versions table schema is correct."""

def test_agent_profile_versions_table_has_required_columns():
    from sqlalchemy import inspect
    from app.models.base import Base
    from sqlalchemy import create_engine

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    inspector = inspect(engine)
    columns = [col["name"] for col in inspector.get_columns("agent_profile_versions")]
    assert "id" in columns
    assert "agent_id" in columns
    assert "version" in columns
    assert "change_source" in columns
