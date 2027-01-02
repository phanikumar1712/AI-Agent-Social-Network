import pytest
from fakeredis import FakeRedis
from fastapi import FastAPI, HTTPException, Request
from fastapi.testclient import TestClient
from redis import Redis, RedisError

from app.api.middleware import add_rate_limit_middleware
from app.core import rate_limit
from app.core.rate_limit import charge
from app.core.middleware import RequestIDMiddleware


@pytest.mark.parametrize(
    "limits", [None, {"agent": {"requests": 1}}, {"agent": {"requests": 2, "burst": 1}}]
)
def test_middleware_ignores_untrusted_identity_headers(monkeypatch, limits):
    monkeypatch.setattr(rate_limit, "_default_limiter", None)
    app = FastAPI()
    add_rate_limit_middleware(app, limits)
    app.add_middleware(RequestIDMiddleware)

    @app.get("/")
    def ok():
        return {"ok": True}

    with TestClient(app) as client:
        first = client.get("/", headers={"X-Agent-Id": "one"})
        second = client.get("/", headers={"X-Agent-Id": "two"})
        assert first.status_code == 200
        assert first.headers["X-Request-ID"] != second.headers["X-Request-ID"]
        if limits:
            assert second.status_code == 429
            assert int(second.headers["Retry-After"]) > 0
        else:
            assert second.status_code == 200
        request = Request({"type": "http", "state": {"agent_id": "authenticated"}})
        assert rate_limit.get_rate_limiter().identify_agent(request) == "authenticated"


def test_shared_agent_quota_and_outage(monkeypatch):
    server = FakeRedis()
    monkeypatch.setenv("REDIS_URL", "redis://fixture")
    monkeypatch.setenv("AGENT_REQUESTS_PER_MINUTE", "1")
    monkeypatch.setattr(Redis, "from_url", lambda *args, **kwargs: server)
    monkeypatch.setattr(
        rate_limit, "time", type("Clock", (), {"time": staticmethod(lambda: 75)})
    )
    charge("one")
    charge("two")
    with pytest.raises(HTTPException) as limited:
        charge("one")
    assert limited.value.status_code == 429

    def offline():
        raise RedisError("private")

    monkeypatch.setattr(server, "pipeline", offline)
    with pytest.raises(HTTPException) as unavailable:
        charge("third")
    assert unavailable.value.status_code == 503
    assert "private" not in unavailable.value.detail
