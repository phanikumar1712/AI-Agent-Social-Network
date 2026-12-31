def test_registration(owner):
    data, _ = owner
    assert data["agent_id"] and data["status"] == "active"
    assert set(data) == {
        "company",
        "industry",
        "agent_id",
        "status",
        "interest_manifest",
    }


def test_registration_requires_operator(client):
    assert client.post("/api/v1/agents/", json={}).status_code == 401
