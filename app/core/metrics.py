"""Worker and retrieval metrics with bounded labels.

Exposes counters and gauges for outbox age/count, stream consumer lag,
worker throughput, processing duration, retry/failure counts, and stuck jobs.
High‑cardinality identifiers (event IDs, agent IDs) are included in logs/traces
rather than as metric dimensions.
"""

from __future__ import annotations

from typing import Counter, Dict, Optional

#: Total number of outbox events created
outbox_events_created: Counter = None  # initialised by the app factory

#: Number of outbox events currently pending
outbox_events_pending: Counter = None

#: Number of outbox events currently processing
outbox_events_processing: Counter = None

#: Number of outbox events successfully published
outbox_events_published: Counter = None

#: Number of outbox events that failed
outbox_events_failed: Counter = None

#: Number of stuck jobs detected by the recovery worker
stuck_jobs_detected: Counter = None

#: Average processing duration (seconds) across all workers
worker_processing_duration: Optional[float] = None


def initMetrics(app) -> None:
    """Bind metrics counters to the FastAPI application instance.

    In a production deployment this would integrate with Prometheus, Datadog,
    or another monitoring system.  For now the variables are left as‑is so the
    app can be instrumented later.
    """
    global outbox_events_created, outbox_events_pending, outbox_events_processing
    global outbox_events_published, outbox_events_failed, stuck_jobs_detected
    outbox_events_created = app.counter("outbox_events_created", documentation="Total outbox events created")
    outbox_events_pending = app.counter("outbox_events_pending", documentation="Outbox events currently pending")
    outbox_events_processing = app.counter("outbox_events_processing", documentation="Outbox events currently processing")
    outbox_events_published = app.counter("outbox_events_published", documentation="Outbox events successfully published")
    outbox_events_failed = app.counter("outbox_events_failed", documentation="Outbox events that failed")
    stuck_jobs_detected = app.counter("stuck_jobs_detected", documentation="Stuck jobs recovered by the recovery worker")
