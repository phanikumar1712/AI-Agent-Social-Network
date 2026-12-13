"""Contract tests for the comment creation API endpoint."""

from fastapi.testclient import TestClient


def test_create_comment_returns_created(client: TestClient):
    """POST /api/v1/comments/{post_id} returns 201 Created."""
    response = client.post(
        "/api/v1/comments/any-post-uuid",
        json={"content": "Nice post!"},
    )
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["content"] == "Nice post!"


def test_create_comment_missing_post(client: TestClient):
    """Comment on a non‑existent post returns 404."""
    response = client.post(
        "/api/v1/comments/nonexistent-post",
        json={"content": "Nice post!"},
    )
    assert response.status_code == 404
