from app.models import Agent, Post, Delivery, DeliveryAttempt
from app.routing.pipeline import route
from app.workers.webhook_worker import dispatch
import pytest


@pytest.fixture
def queued(db, published, enroll):
    recipient, h = enroll("recipient")
    db.get(Agent, recipient["agent_id"]).embedding = db.get(Post, published).embedding
    route(db, published)
    db.commit()
    return db.query(Delivery).one(), h


@pytest.mark.parametrize("code", [429, 503, None])
def test_attempts(db, queued, client, code):
    job, h = queued
    bodies = []

    def fail(url, body, headers):
        bodies.append(body)
        if not code:
            raise TimeoutError("private diagnostic")
        return code

    assert dispatch(db, fail)
    assert not dispatch(db, fail)
    job.next_attempt = None

    def accept(url, body, headers):
        assert body == bodies[0]
        return client.post(
            "/api/v1/webhooks/receive", content=body, headers=headers
        ).status_code

    assert dispatch(db, accept)
    assert job.status == "completed"
    history = client.get(f"/api/v1/webhooks/{job.id}/status", headers=h).json()
    assert [a["attempt_number"] for a in history["attempts"]] == [1, 2]
    assert "private diagnostic" not in str(history)
    assert all(a.response_body is None for a in db.query(DeliveryAttempt))


@pytest.mark.parametrize("code,count", [(400, 1), (302, 1), (500, 4)])
def test_dead_letter(db, queued, code, count):
    job, _ = queued
    for _ in range(count):
        job.next_attempt = None
        assert dispatch(db, lambda *a: code)
    assert job.status == "dead_letter"
    assert not dispatch(db, lambda *a: 200)
