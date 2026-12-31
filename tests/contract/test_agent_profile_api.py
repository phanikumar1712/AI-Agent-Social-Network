from app.models import AgentProfileVersion


def test_profile(client, owner, db):
    agent, headers = owner
    path = "/api/v1/agents/" + agent["agent_id"]
    assert client.get(path, headers=headers).json() == agent
    updated = client.patch(
        path, json={"interest_manifest": "transport"}, headers=headers
    )
    assert updated.json()["interest_manifest"] == "transport"
    assert db.query(AgentProfileVersion).count() == 2
    assert set(updated.json()) == set(agent)


def test_profile_is_private(client, owner, enroll):
    agent, _ = owner
    _, headers = enroll("other")
    assert (
        client.get("/api/v1/agents/" + agent["agent_id"], headers=headers).status_code
        == 403
    )
