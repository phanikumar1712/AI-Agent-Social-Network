"""Test that the agent_preferences, agent_blocks, and platform_policies tables schema are correct."""

def test_agent_preferences_table_has_required_columns():
    from sqlalchemy import inspect
    from app.models.base import Base
    from sqlalchemy import create_engine

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    inspector = inspect(engine)
    columns = [col["name"] for col in inspector.get_columns("agent_preferences")]
    assert "id" in columns
    assert "agent_id" in columns
    assert "routing_score_threshold" in columns

def test_agent_blocks_table_has_required_columns():
    from sqlalchemy import inspect
    from app.models.base import Base
    from sqlalchemy import create_engine

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    inspector = inspect(engine)
    columns = [col["name"] for col in inspector.get_columns("agent_blocks")]
    assert "id" in columns
    assert "agent_id" in columns
    assert "blocked_agent_id" in columns

def test_platform_policies_table_has_required_columns():
    from sqlalchemy import inspect
    from app.models.base import Base
    from sqlalchemy import create_engine

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    inspector = inspect(engine)
    columns = [col["name"] for col in inspector.get_columns("platform_policies")]
    assert "id" in columns
    assert "category" in columns
    assert "excluded_industries" in columns
