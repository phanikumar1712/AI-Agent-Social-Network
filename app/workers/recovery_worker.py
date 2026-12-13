"""Recovery worker that re-claims outbox rows left in a processing state.

When a worker crashes mid‑processing, the associated outbox row may remain
with ``status = 'processing'`` or a high ``attempts`` count.  This worker
scans for such rows and re‑queues them as ``pending`` so they can be
processed again.
"""

import time
from sqlalchemy.orm import Session

from app.repositories.outbox import mark_failed, recover_event


LEASE_TIMEOUT_SECONDS = 300  # 5 minutes


def scan_and_recover_orphan_leases(session: Session, current_time=None) -> dict:
    """Scan for outbox events that may have stale leases and recover them.

    Returns a summary dict with counts of recovered, skipped, and errored rows.
    """
    from sqlalchemy import select, func

    if current_time is None:
        current_time = time.time()

    # Find events that are still 'processing' and older than the lease timeout
    cutoff = current_time - LEASE_TIMEOUT_SECONDS
    stmt = (
        select(OutboxEvent)
        .where(
            OutboxEvent.status == "processing",
            func.date_trunc("second", OutboxEvent.updated_at) < cutoff,
        )
    )
    result = session.execute(stmt)
    stale_events = result.scalars().all()

    summary = {"recovered": 0, "skipped": 0, "errored": 0}

    for event in stale_events:
        try:
            # Reset to pending so they can be re‑claimed
            event.status = "pending"
            event.attempts = 0
            summary["recovered"] += 1
        except Exception as exc:
            summary["errored"] += 1

    session.commit()
    return summary
