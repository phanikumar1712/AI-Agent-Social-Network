from datetime import datetime, timezone, timedelta
from app.repositories.outbox import claim
from app.models import OutboxEvent


def test_stuck_job_lease_expires(db, published):
    row = db.get(OutboxEvent, published)
    row.status = "processing"
    row.leased_at = datetime.now(timezone.utc)
    assert claim(db) is None
    row.leased_at -= timedelta(minutes=3)
    assert claim(db).id == published


def test_completed_jobs_not_reopened(db, published):
    db.get(OutboxEvent, published).status = "published"
    assert claim(db) is None
