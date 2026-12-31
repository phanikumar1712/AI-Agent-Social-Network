import logging
from redis.exceptions import ResponseError
from app.workers.outbox_publisher import STREAM
from app.routing.pipeline import route

GROUP = "routing-v1"


def consume(db, redis, consumer, idle_ms=60000):
    try:
        redis.xgroup_create(STREAM, GROUP, id="0", mkstream=True)
    except ResponseError as exc:
        if "BUSYGROUP" not in str(exc):
            raise
    messages = redis.xautoclaim(STREAM, GROUP, consumer, idle_ms, "0-0", count=1)[1]
    if not messages:
        batches = redis.xreadgroup(GROUP, consumer, {STREAM: ">"}, count=1, block=500)
        if not batches:
            return False
        messages = batches[0][1]
    message_id, fields = messages[0]
    route(db, fields["event_id"])
    db.commit()
    logging.info("routing_run=%s stream_id=%s", fields["event_id"], message_id)
    redis.xack(STREAM, GROUP, message_id)
    return True
