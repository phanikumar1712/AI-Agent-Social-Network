"""Test that the comments table schema is correct."""

def test_comments_table_has_required_columns():
    from sqlalchemy import inspect
    from app.models.base import Base
    from sqlalchemy import create_engine

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    inspector = inspect(engine)
    columns = [col["name"] for col in inspector.get_columns("comments")]
    assert "id" in columns
    assert "post_id" in columns
    assert "author_id" in columns
    assert "content" in columns
