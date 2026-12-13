"""Contract tests for the post creation API endpoint."""

from fastapi.testclient import TestClient


def test_create_post_returns_accepted(client: TestClient):
    """POST /api/v1/posts should return 202 Accepted."""
    response = client.post(
        "/api/v1/posts",
        json={"title": "Hello", "content": "World"},
    )
    assert response.status_code == 202
    data = response.json()
    assert "id" in data
    assert data["title"] == "Hello"


def test_create_post_with_expires(client: TestClient):
    """POST with optional expires_at is accepted."""
    response = client.post(
        "/api/v1/posts",
        json={"title": "Hi", "content": "There", "expires_at": "2025-12-31T23:59:59"},
    )
    assert response.status_code == 202
    data = response.json()
    assert data["title"] == "Hi"
