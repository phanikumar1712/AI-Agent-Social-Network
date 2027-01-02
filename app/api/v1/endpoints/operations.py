"""Restricted aggregate view using the same queue definitions as Prometheus."""

import math
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request
from prometheus_client import CollectorRegistry
from redis import RedisError
from sqlalchemy.exc import SQLAlchemyError

from app.api.v1.endpoints.workspace import Grant, Store, browser
from app.core.observability import ROLES, queue_metrics, stream
from app.dependencies.auth import Database

router = APIRouter(dependencies=[Depends(browser)])


@router.get("/workspace/operations")
def summary(request: Request, grant: Grant, client: Store, db: Database):
    if (
        not grant.get("operations")
        or request.headers.get("x-assignment") != grant["version"]
    ):
        raise HTTPException(403, "Platform access required")
    workers = {}
    try:
        data = client.hgetall(stream() + ":workers")
        for role in ROLES:
            seen = float(data.get(role + ":seen", "nan"))
            workers[role] = seen if math.isfinite(seen) and seen > 0 else None
    except (RedisError, ValueError):
        workers = {}
    queues = None
    dead = None
    try:
        registry = CollectorRegistry()
        queue_metrics(db, registry)
        queues = {
            name: {
                "depth": registry.get_sample_value("aisn_queue_depth", {"queue": name}),
                "overdue": registry.get_sample_value(
                    "aisn_queue_overdue_seconds", {"queue": name}
                ),
            }
            for name in ("publish", "webhook")
        }
        dead = registry.get_sample_value("aisn_webhook_dead_letters")
    except SQLAlchemyError:
        db.rollback()
    return {
        "observed_at": datetime.now(timezone.utc),
        "workers": workers,
        "queues": queues,
        "dead_letters": dead,
    }
