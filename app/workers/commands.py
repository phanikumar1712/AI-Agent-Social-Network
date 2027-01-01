"""Independent worker processes. Stop after the current transaction on SIGTERM."""

import logging
import os
import signal
import threading
import time
from app.core.observability import report
from uuid import uuid4
import click
from redis import Redis
from sqlalchemy.orm import Session
from app.core.database import engine
from app.workers.outbox_publisher import publish
from app.workers.event_consumer import consume
from app.workers.webhook_worker import dispatch


@click.command()
@click.argument("role", type=click.Choice(["publish", "routing", "webhook"]))
@click.option("--once", is_flag=True)
def worker(role, once):
    logging.basicConfig(level=logging.INFO)
    stop = threading.Event()
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, lambda *args: stop.set())
    broker = Redis.from_url(
        os.environ["REDIS_URL"], decode_responses=True, socket_timeout=5
    )
    consumer = str(uuid4())
    last_report = None
    while not stop.is_set():
        start = time.monotonic()
        try:
            with Session(engine()) as db:
                if role == "publish":
                    worked = publish(db, broker)
                elif role == "routing":
                    worked = consume(db, broker, consumer)
                else:
                    worked = dispatch(db)
        except Exception as exc:
            report(broker, role, "error", time.monotonic() - start)
            if once:
                raise
            logging.error("worker=%s error=%s", role, type(exc).__name__)
            stop.wait(2)
            continue
        if worked or last_report is None or start - last_report >= 10:
            report(
                broker, role, "worked" if worked else "idle", time.monotonic() - start
            )
            last_report = start
        if once:
            return
        if not worked:
            stop.wait(0.25)


if __name__ == "__main__":
    worker()
