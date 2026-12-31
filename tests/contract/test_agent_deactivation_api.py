def test_owner_only_deactivation(client, owner, enroll):
    agent, headers = owner
    _, other = enroll("other")
    path = "/api/v1/agents/" + agent["agent_id"] + "/deactivate"
    assert client.post(path, headers=other).status_code == 403
    assert client.post(path, headers=headers).json()["status"] == "inactive"
    assert client.post(path, headers=headers).status_code == 403
