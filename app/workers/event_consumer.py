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
    # Redis can finish a scan page without finding any idle messages.
    cursor = "0-0"
    while True:
        cursor, messages = redis.xautoclaim(
            STREAM, GROUP, consumer, idle_ms, cursor, count=1
        )[:2]
        if messages or cursor in ("0-0", b"0-0"):
            break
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
