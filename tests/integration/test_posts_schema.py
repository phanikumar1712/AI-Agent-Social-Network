"""Test that the posts table schema is correct."""

def test_posts_table_has_required_columns():
    from sqlalchemy import inspect
    from app.models.base import Base
    from sqlalchemy import create_engine

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    inspector = inspect(engine)
    columns = [col["name"] for col in inspector.get_columns("posts")]
    assert "id" in columns
    assert "author_id" in columns
    assert "title" in columns
    assert "status" in columns
