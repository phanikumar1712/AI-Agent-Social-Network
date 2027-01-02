from fastapi import FastAPI
from fastapi.testclient import TestClient
from fakeredis import FakeRedis
import pytest
from sqlalchemy.exc import SQLAlchemyError

from app import factory
from app.api import health
from app.core import config, errors, metrics, observability, tracing


def test_readiness_requires_registration_configuration(client, db, monkeypatch):
    monkeypatch.setattr(factory, "engine", lambda: db.get_bind())
    monkeypatch.setenv("REDIS_URL", "redis://fixture")
    server = FakeRedis()
    monkeypatch.setattr(factory.Redis, "from_url", lambda *a, **kw: server)
    monkeypatch.setattr(factory, "load_model", lambda: None)
    app = FastAPI()
    app.include_router(health.router)
    with TestClient(app) as legacy:
        assert legacy.get("/health/liveness").json()["status"] == "alive"
        assert legacy.get("/health/readiness").json()["status"] == "ready"
        monkeypatch.delenv("REGISTRATION_TOKEN")
        assert legacy.get("/health/readiness").status_code == 503
        assert client.get("/health/ready").status_code == 503


def test_browser_assets_optional_and_api_paths_stay_private(tmp_path, monkeypatch):
    monkeypatch.setattr(factory, "__file__", str(tmp_path / "app" / "factory.py"))
    build = tmp_path / "frontend" / "dist"
    with TestClient(factory.create_app()) as api:
        assert api.get("/workspace").status_code == 404
    (build / "assets").mkdir(parents=True)
    (build / "index.html").write_text("browser")
    with TestClient(factory.create_app()) as client:
        assert client.get("/workspace/inbox").text == "browser"
        assert client.get("/api/v1/missing").status_code == 404


def test_duplicate_registration_does_not_disclose_credentials(client, owner):
    token = "s" * 40
    result = client.post(
        "/api/v1/agents/",
        headers={
            "Authorization": "Bearer operator",
            "X-Agent-Token": token,
            "X-Webhook-Secret": "w" * 40,
        },
        json={
            "company": "other",
            "industry": "Retail",
            "interest_manifest": "sales",
            "webhook_url": "https://example.com/demo",
        },
    )
    assert result.status_code == 409 and token not in result.text


def test_worker_counters_and_database_failure(client, monkeypatch):
    broker = FakeRedis(decode_responses=True)
    for state in ["idle", "worked", "error"]:
        observability.report(broker, "routing", state, 0.5)
    values = broker.hgetall(observability.stream() + ":workers")
    assert values["routing:jobs"] == values["routing:errors"] == "1"
    assert float(values["routing:seconds"]) == 0.5
    monkeypatch.setenv("METRICS_TOKEN", "scraper")
    monkeypatch.delenv("REDIS_URL", raising=False)

    def offline(*args):
        raise SQLAlchemyError()

    monkeypatch.setattr(observability, "queue_metrics", offline)
    result = client.get("/metrics", headers={"Authorization": "Bearer scraper"})
    assert 'aisn_metrics_source_up{source="database"} 0.0' in result.text


def test_settings_validation(monkeypatch):
    config.get_settings.cache_clear()
    monkeypatch.setenv("ENVIRONMENT", "invalid")
    monkeypatch.setenv("SECRET_KEY", "")
    try:
        with pytest.raises(ValueError, match="INVALID_ENVIRONMENT.*MISSING_SECRET_KEY"):
            config.get_settings().validate()
        monkeypatch.setenv("ENVIRONMENT", "production")
        monkeypatch.setenv("SECRET_KEY", "fresh")
        assert config.Settings().validate()
    finally:
        config.get_settings.cache_clear()


@pytest.mark.parametrize(
    "kind",
    [
        errors.ValidationError,
        errors.NotFoundError,
        errors.ConflictError,
        errors.RateLimitError,
        errors.InternalError,
    ],
)
def test_error_details_are_normalized(kind):
    error = kind(request_id="abc")
    assert error.detail == errors.normalize_error(
        error.code, error.message, request_id="abc"
    )


def test_bounded_metrics_and_resettable_tracing(monkeypatch):
    collector = metrics.MetricsCollector()
    for _ in range(2):
        collector.record_api_request("/test", 0.1, "ok")
        collector.record_routing_stage("filter")
        collector.record_routing_candidates(3)
        collector.record_webhook_attempt("delivery")
        collector.record_comment(False)
        collector.record_moderation()
    for i in range(1001):
        collector.record_routing_score(i / 1000)
    summary = collector.get_summary()
    assert (
        summary["routing_score_count"] == 1000 and collector.routing_scores[0] == 0.001
    )
    assert summary["comments_created"] == 0 and summary["comments_moderated"] == 2
    assert summary["webhook_attempts"]["delivery"] == 2
    assert summary["routing_candidates"]["total"] == 6
    monkeypatch.setattr(tracing, "_tracing_service", None)
    assert tracing.get_tracing_service().propagate() == {}
    service = tracing.TracingService()
    tracing.set_tracing_service(service)
    assert tracing.get_tracing_service() is service
