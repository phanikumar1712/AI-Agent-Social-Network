"""Test that the webhook_secrets table schema is correct."""

def test_webhook_secrets_table_has_required_columns():
    from sqlalchemy import inspect
    from app.models.base import Base
    from sqlalchemy import create_engine

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    inspector = inspect(engine)
    columns = [col["name"] for col in inspector.get_columns("webhook_secrets")]
    assert "id" in columns
    assert "agent_id" in columns
    assert "key_id" in columns
    assert "status" in columns
