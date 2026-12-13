"""Contract tests for the agent registration API endpoint."""

from fastapi.testclient import TestClient


def test_agent_registration_returns_agent(client: TestClient):
    """A GET/POST to the registration endpoint should return an agent payload."""
    response = client.get("/api/v1/agents/register")
    assert response.status_code in (200, 201, 202)
    data = response.json()
    assert "id" in data


def test_agent_registration_unknown(client: TestClient):
    """When no agents exist, the endpoint should return 202 or a sensible error."""
    response = client.get("/api/v1/agents/register")
    assert response.status_code in (200, 201, 202)

