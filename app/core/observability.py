"""Bounded Prometheus labels and shared, stream-scoped worker telemetry."""

import hmac
import logging
import os
import time
from datetime import datetime, timezone

from fastapi import Header, HTTPException
from prometheus_client import (
    CollectorRegistry,
    Counter,
    Gauge,
    Histogram,
    generate_latest,
)
from redis import Redis
from redis.exceptions import RedisError
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from starlette.responses import Response

from app.dependencies.auth import Database
from app.models import Delivery, OutboxEvent
from app.workers.event_consumer import GROUP

ROLES = ("publish", "routing", "webhook")


def stream():
    return os.getenv("EVENT_STREAM", "aisn:published")


def report(broker, role, outcome, elapsed):
    """Record completed loops independently of the business transaction."""
    try:
        key = stream() + ":workers"
        with broker.pipeline() as pipe:
            if outcome != "error":
                pipe.hset(key, role + ":seen", time.time())
            if outcome == "worked":
                pipe.hincrby(key, role + ":jobs", 1)
                pipe.hincrbyfloat(key, role + ":seconds", elapsed)
            elif outcome == "error":
                pipe.hincrby(key, role + ":errors", 1)
            pipe.execute()
    except RedisError:
        logging.warning("worker=%s telemetry unavailable", role)


def worker_metrics(registry):
    with Redis.from_url(
        os.environ["REDIS_URL"],
        decode_responses=True,
        socket_timeout=1,
        socket_connect_timeout=1,
    ) as broker:
        data = broker.hgetall(stream() + ":workers")
        groups = broker.xinfo_groups(stream()) if broker.exists(stream()) else []
    group = next((g for g in groups if g["name"] == GROUP), None)
    Gauge("aisn_routing_pending", "Unacknowledged messages", registry=registry).set(
        group["pending"] if group else 0
    )
    lag = group.get("lag") if group else None
    Gauge(
        "aisn_routing_lag", "Unread stream entries, NaN when unknown", registry=registry
    ).set(lag if lag is not None else float("nan"))
    alive = Gauge(
        "aisn_worker_up",
        "Successful loop within 30 seconds",
        ["role"],
        registry=registry,
    )
    jobs = Counter("aisn_worker_jobs", "Nonempty loops", ["role"], registry=registry)
    errors = Counter(
        "aisn_worker_errors", "Unhandled loop errors", ["role"], registry=registry
    )
    seconds = Counter(
        "aisn_worker_seconds", "Time in nonempty loops", ["role"], registry=registry
    )
    for role in ROLES:
        alive.labels(role).set(
            int(time.time() - float(data.get(role + ":seen", 0)) < 30)
        )
        jobs.labels(role).inc(int(data.get(role + ":jobs", 0)))
        errors.labels(role).inc(int(data.get(role + ":errors", 0)))
        seconds.labels(role).inc(float(data.get(role + ":seconds", 0)))


def queue_metrics(db, registry):
    depth = Gauge(
        "aisn_queue_depth",
        "Unfinished jobs including delayed retries",
        ["queue"],
        registry=registry,
    )
    age = Gauge(
        "aisn_queue_overdue_seconds",
        "Seconds since oldest scheduled attempt",
        ["queue"],
        registry=registry,
    )
    for name, model, due, filters in [
        (
            "publish",
            OutboxEvent,
            OutboxEvent.available_at,
            [
                OutboxEvent.event_type == "post.published",
                OutboxEvent.status.in_(["pending", "processing"]),
            ],
        ),
        (
            "webhook",
            Delivery,
            func.coalesce(Delivery.next_attempt, Delivery.created_at),
            [Delivery.status == "pending"],
        ),
    ]:
        count, oldest = db.execute(
            select(func.count(), func.min(due)).select_from(model).where(*filters)
        ).one()
        depth.labels(name).set(count)
        if oldest and oldest.tzinfo is None:
            oldest = oldest.replace(tzinfo=timezone.utc)
        age.labels(name).set(
            max(0, (datetime.now(timezone.utc) - oldest).total_seconds())
            if oldest
            else 0
        )
    dead = db.scalar(
        select(func.count())
        .select_from(Delivery)
        .where(Delivery.status == "dead_letter")
    )
    Gauge("aisn_webhook_dead_letters", "Current dead letters", registry=registry).set(
        dead
    )


def install(app):
    api = CollectorRegistry()
    latency = Histogram(
        "aisn_http_request_seconds",
        "Time to response headers",
        ["route", "status"],
        registry=api,
    )

    @app.middleware("http")
    async def measure(request, call_next):
        started = time.perf_counter()
        status = 500
        try:
            response = await call_next(request)
            status = response.status_code
            return response
        finally:
            route = getattr(request.scope.get("route"), "path", "unmatched")
            latency.labels(route, str(status)).observe(time.perf_counter() - started)

    @app.get("/metrics", include_in_schema=False)
    def metrics(db: Database, authorization: str = Header("")):
        token = os.getenv("METRICS_TOKEN")
        if not token or not hmac.compare_digest(
            authorization.encode(), f"Bearer {token}".encode()
        ):
            raise HTTPException(401, "Metrics credential required")
        registry = CollectorRegistry()
        available = Gauge(
            "aisn_metrics_source_up",
            "Can read telemetry source",
            ["source"],
            registry=registry,
        )
        try:
            worker_metrics(registry)
            available.labels("redis").set(1)
        except (RedisError, KeyError, ValueError):
            available.labels("redis").set(0)
        try:
            queue_metrics(db, registry)
            available.labels("database").set(1)
        except SQLAlchemyError:
            available.labels("database").set(0)
        return Response(
            generate_latest(api) + generate_latest(registry),
            media_type="text/plain; version=0.0.4",
            headers={"Cache-Control": "no-store"},
        )
