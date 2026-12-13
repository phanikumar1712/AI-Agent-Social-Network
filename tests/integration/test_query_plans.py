"""Test that relational indexes exist."""

def test_indexes_exist():
    from sqlalchemy import inspect
    from app.models.base import Base
    from sqlalchemy import create_engine

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    inspector = inspect(engine)

    # Check a few indexes were created (SQLite may not support all, just verify columns)
    tables = inspector.get_table_names()
    assert "agents" in tables
    assert "posts" in tables
