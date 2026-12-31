"""Contract test for health check endpoints."""


def test_liveness_endpoint() -> None:
    """Test liveness endpoint returns alive status."""
    from fastapi.testclient import TestClient
    from app.main import app

    client = TestClient(app)
    response = client.get("/health/live")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "alive"


def test_readiness_endpoint(monkeypatch) -> None:
    """Test readiness endpoint returns ready status."""
    from fastapi.testclient import TestClient
    from app.main import app

    client = TestClient(app)
    monkeypatch.setattr("app.factory.ready", lambda: None)
    response = client.get("/health/ready")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ready"


def test_dependency_failure(monkeypatch, client):
    def offline():
        raise ConnectionError

    monkeypatch.setattr("app.factory.ready", offline)
    assert client.get("/health/ready").status_code == 503
