"""Contract tests for the comment listing API endpoint."""

from fastapi.testclient import TestClient


def test_list_comments_returns_page(client: TestClient):
    """GET /api/v1/comments returns a page of comments."""
    response = client.get("/api/v1/comments?cursor=null&limit=20")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_list_comments_with_cursor(client: TestClient):
    """GET /api/v1/comments with a cursor works."""
    response = client.get(
        "/api/v1/comments?cursor=00000000-0000-0000-0000-000000000000&limit=20"
    )
    assert response.status_code == 200
