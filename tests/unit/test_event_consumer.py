from unittest.mock import Mock
import pytest
from app.workers.event_consumer import consume, GROUP, STREAM


def test_no_work():
    redis = Mock()
    redis.xautoclaim.return_value = ("0-0", [])
    redis.xreadgroup.return_value = []
    assert not consume(None, redis, "worker")
    redis.xgroup_create.assert_called_once_with(STREAM, GROUP, id="0", mkstream=True)


def test_crash_before_commit_does_not_ack(db, published, monkeypatch):
    redis = Mock()
    redis.xautoclaim.return_value = ("0-0", [("10-1", {"event_id": published})])
    original = db.commit
    monkeypatch.setattr(db, "commit", Mock(side_effect=RuntimeError))
    with pytest.raises(RuntimeError):
        consume(db, redis, "consumer")
    redis.xack.assert_not_called()
    db.rollback()
    monkeypatch.setattr(db, "commit", original)
    assert consume(db, redis, "consumer")
    redis.xack.assert_called_once_with(STREAM, GROUP, "10-1")


def test_reclaim_continues_past_fresh_pending_messages(db, published):
    redis = Mock()
    redis.xautoclaim.side_effect = [
        ("11-0", [], []),
        ("0-0", [("12-0", {"event_id": published})], []),
    ]
    assert consume(db, redis, "worker")
    assert [call.args[4] for call in redis.xautoclaim.call_args_list] == ["0-0", "11-0"]
    redis.xreadgroup.assert_not_called()
    redis.xack.assert_called_once_with(STREAM, GROUP, "12-0")
