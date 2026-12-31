"""Integration test for webhook failure scenarios."""

from app.repositories.deliveries import record


def test_webhook_failure_timeout(db):
    from app.models import Delivery, DeliveryAttempt

    job = Delivery(routing_log_id="log", recipient_agent_id="agent")
    db.add(job)
    db.flush()
    record(db, job, None, "timeout")
    assert job.next_attempt and job.status == "pending"
    assert db.query(DeliveryAttempt).one().error == "timeout"


def test_webhook_failure_permanent_4xx() -> None:
    """Test webhook handling of permanent 4xx responses."""
    from app.services.webhook_retry import WebhookRetry

    retry = WebhookRetry()

    # 400, 401, 403, 404 should be permanent
    for code in [400, 401, 403, 404]:
        assert retry.classify(code) == "permanent"


def test_webhook_failure_5xx_triggers_retry() -> None:
    """Test that 5xx triggers retry classification."""
    from app.services.webhook_retry import WebhookRetry

    retry = WebhookRetry()

    # 5xx should be retryable
    for code in [500, 502, 503, 504]:
        assert retry.classify(code) == "retryable"


def test_worker_crash_before_recording(db):
    from app.models import Delivery, DeliveryAttempt
    from app.repositories.deliveries import due

    job = Delivery(
        routing_log_id="log", recipient_agent_id="agent", idempotency_key="event:agent"
    )
    db.add(job)
    db.commit()
    first = due(db)
    record(db, first, 200)
    db.flush()
    db.rollback()
    replay = due(db)
    assert replay.idempotency_key == "event:agent"
    record(db, replay, 200)
    db.commit()
    assert due(db) is None
    assert db.query(DeliveryAttempt).one().attempt_number == 1
