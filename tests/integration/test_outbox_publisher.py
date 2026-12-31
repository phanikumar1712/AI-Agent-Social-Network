from unittest.mock import Mock
from redis.exceptions import ConnectionError
from app.models import OutboxEvent
from app.workers.outbox_publisher import publish, STREAM


def test_publish(db, published):
    redis = Mock()
    redis.xadd.return_value = "10-1"
    assert publish(db, redis)
    redis.xadd.assert_called_once_with(STREAM, {"event_id": published})
    assert db.get(OutboxEvent, published).stream_id == "10-1"
    assert not publish(db, redis)


def test_failure_retry(db, published):
    redis = Mock()
    redis.xadd.side_effect = ConnectionError()
    assert publish(db, redis)
    row = db.get(OutboxEvent, published)
    assert row.retry_count == 1 and row.status == "pending"
    assert not publish(db, redis)
