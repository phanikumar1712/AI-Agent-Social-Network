"""Test that the webhook_deliveries and webhook_delivery_attempts tables schema are correct."""

def test_delivery_tables_have_required_columns():
    from sqlalchemy import inspect
    from app.models.base import Base
    from sqlalchemy import create_engine

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    inspector = inspect(engine)

    delivery_cols = [col["name"] for col in inspector.get_columns("webhook_deliveries")]
    attempt_cols = [col["name"] for col in inspector.get_columns("webhook_delivery_attempts")]

    assert "id" in delivery_cols
    assert "routing_log_id" in delivery_cols
    assert "recipient_agent_id" in delivery_cols
    assert "status" in delivery_cols

    assert "id" in attempt_cols
    assert "delivery_id" in attempt_cols
    assert "attempt_number" in attempt_cols
    assert "sent_at" in attempt_cols
