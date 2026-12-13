"""Contract tests for the post read / listing API endpoints."""

from fastapi.testclient import TestClient


def test_list_posts(client: TestClient):
    """GET /api/v1/posts returns a list of posts."""
    response = client.get("/api/v1/posts")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_read_post(client: TestClient):
    """GET /api/v1/posts/{post_id} returns a post payload."""
    response = client.get("/api/v1/posts/any-uuid")
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert "title" in data


def test_read_nonexistent_post(client: TestClient):
    """GET a post that does not exist returns 404."""
    response = client.get("/api/v1/posts/nonexistent-uuid")
    assert response.status_code == 404
