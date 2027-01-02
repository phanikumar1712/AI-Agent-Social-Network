import pytest
from fakeredis import FakeRedis
from app.models import Agent
from app.services.operators import issue
from app.api.v1.endpoints import workspace


@pytest.fixture
def operator(client, db, monkeypatch):
    server = FakeRedis(decode_responses=True)
    monkeypatch.setattr(workspace, "store", lambda: server)
    agents = [
        Agent(company=name, industry="Freight", interest_manifest="Shipping")
        for name in ("One", "Two")
    ]
    db.add_all(agents)
    db.commit()
    client.headers["X-Relay"] = "browser"
    return server, agents[0].id, agents[1].id


base = "/api/v1/workspace"


def signin(client, server, agent, permissions):
    code = issue(server, "alice", {agent: permissions})
    assert client.post(base + "/login", json={"code": code}).is_success
    session = client.get(base + "/session").json()
    client.headers["X-Assignment"] = session["version"]
    assert [a["id"] for a in session["agents"]] == [agent]
    return code


def test_invitation(client, operator):
    server, a, b = operator
    code = signin(client, server, a, [])
    assert client.post(base + "/login", json={"code": code}).status_code == 401
    assert (
        client.post(
            base + "/logout", headers={"Sec-Fetch-Site": "cross-site"}
        ).status_code
        == 403
    )
    server.delete("relay:grant:alice")
    assert client.get(base + "/session").status_code == 401
    signin(client, server, b, [])
    assert client.post(base + "/logout").is_success
    assert client.get(base + "/session").status_code == 401
