"""Time signed dispatch and persistence with a deterministic in-process transport."""

from time import perf_counter
from collections import Counter
import json
import numpy as np
from app.models import Delivery
from app.services.webhook_signing import WebhookSigning
from app.workers.webhook_worker import dispatch


def summary(samples):
    return {
        "count": len(samples),
        "per_second": round(len(samples) / sum(samples), 2),
        "latency_ms": {
            f"p{p}": round(float(np.percentile(samples, p)) * 1000, 2)
            for p in (50, 95, 99)
        },
    }


def exercise_dispatch(db, secret):
    samples = []
    attempts = Counter()

    def transport(url, body, headers):
        assert WebhookSigning.unsign(
            secret,
            headers["X-Webhook-Signature"],
            int(headers["X-Webhook-Timestamp"]),
            body,
        )
        key = json.loads(body)["delivery_id"]
        attempts[key] += 1
        return 503 if url.endswith("/1") and attempts[key] == 1 else 200

    def drain():
        while True:
            start = perf_counter()
            if not dispatch(db, transport):
                break
            samples.append(perf_counter() - start)

    drain()
    completed = db.query(Delivery).filter_by(status="completed").count()
    assert completed >= 30
    # Advance delayed retries without sleeping. Durations exclude backoff.
    db.query(Delivery).filter_by(status="pending").update({"next_attempt": None})
    db.commit()
    drain()
    assert len(attempts) == 60 and sum(attempts.values()) == 90
    assert db.query(Delivery).filter_by(status="completed").count() == 60
    return {
        **summary(samples),
        "injected_503": 30,
        "completed_before_forced_retry": completed,
        "completed": 60,
        "remaining": 0,
    }
