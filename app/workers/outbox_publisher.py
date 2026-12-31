import os
from datetime import datetime, timezone, timedelta
from redis.exceptions import RedisError
from app.repositories.outbox import claim

STREAM = os.getenv("EVENT_STREAM", "aisn:published")


def publish(db, redis):
    event = claim(db)
    if event is None:
        return False
    now = datetime.now(timezone.utc)
    try:
        event.stream_id = redis.xadd(STREAM, {"event_id": event.id})
    except RedisError as exc:
        event.retry_count += 1
        event.status = "pending"
        event.available_at = now + timedelta(seconds=2 ** min(event.retry_count, 8))
        event.error_info = type(exc).__name__
    else:
        event.status = "published"
        event.published_at = now
        event.error_info = None
    db.commit()
    return True
