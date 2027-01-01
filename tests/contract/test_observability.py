from datetime import datetime, timedelta, timezone

from prometheus_client.parser import text_string_to_metric_families
from redis.exceptions import ConnectionError

from app.core import observability
from app.models import OutboxEvent


def test_metrics_requires_separate_token(client, monkeypatch):
    monkeypatch.delenv("METRICS_TOKEN", raising=False)
    assert client.get("/metrics").status_code == 401
    monkeypatch.setenv("METRICS_TOKEN", "scraper")
    assert (
        client.get("/metrics", headers={"Authorization": "Bearer operator"}).status_code
        == 401
    )


def test_partial_scrape_keeps_other_sources_and_omits_identifiers(
    client, db, monkeypatch
):
    monkeypatch.setenv("METRICS_TOKEN", "scraper")
    monkeypatch.delenv("REDIS_URL", raising=False)
    db.add(
        OutboxEvent(
            event_type="post.published",
            aggregate_id="private-id",
            payload={"content": "private-data"},
            available_at=datetime.now(timezone.utc) - timedelta(minutes=3),
        )
    )
    db.commit()
    client.get("/api/v1/routing/status/private-id")
    response = client.get("/metrics", headers={"Authorization": "Bearer scraper"})
    assert response.status_code == 200
    assert list(text_string_to_metric_families(response.text))
    assert 'aisn_metrics_source_up{source="redis"} 0.0' in response.text
    assert 'aisn_queue_depth{queue="publish"} 1.0' in response.text
    age = next(
        line
        for line in response.text.splitlines()
        if line.startswith('aisn_queue_overdue_seconds{queue="publish"}')
    )
    assert float(age.split()[-1]) >= 180
    assert "aisn_http_request_seconds_count" in response.text
    assert all(
        s not in response.text for s in ("private-id", "private-data", "scraper")
    )


def test_redis_telemetry_failure_does_not_fail_worker():
    class Offline:
        def pipeline(self):
            raise ConnectionError()

    observability.report(Offline(), "publish", "worked", 0.2)
