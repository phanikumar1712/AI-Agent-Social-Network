"""Contract tests for standardized error responses."""

from fastapi.testclient import TestClient


def test_validation_error(client: TestClient, owner):
    """Request with invalid data returns 422 with error envelope."""
    response = client.post(
        "/api/v1/posts", headers=owner[1], json={"title": "", "content": ""}
    )
    assert response.status_code == 422
    data = response.json()
    assert "error" in data


def test_not_found_error(client: TestClient):
    """Request for a resource that does not exist returns 404."""
    response = client.get("/api/v1/posts/nonexistent")
    assert response.status_code == 404
    data = response.json()
    assert "error" in data


def test_unauthorized_error(client: TestClient):
    """Request without authentication returns 401."""
    response = client.get(
        "/api/v1/agents/private", headers={"Authorization": "Bearer invalid"}
    )
    assert response.status_code == 401
    data = response.json()
    assert "error" in data
