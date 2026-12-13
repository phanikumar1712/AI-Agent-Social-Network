"""Contract tests for the agent deactivation API endpoint."""

from fastapi.testclient import TestClient


def test_deactivate_agent(client: TestClient):
    """POST /api/v1/agents/{agent_id}/deactivate returns the updated profile."""
    response = client.post("/api/v1/agents/any-uuid/deactivate")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "inactive"


def test_deactivate_agent_twice(client: TestClient):
    """Calling deactivate twice should still return inactive status."""
    client.post("/api/v1/agents/any-uuid/deactivate")
    response = client.post("/api/v1/agents/any-uuid/deactivate")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "inactive"
