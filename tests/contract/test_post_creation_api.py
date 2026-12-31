from app.models import OutboxEvent, Post


def test_persist_and_replay(client, owner, db):
    agent, headers = owner
    headers["Idempotency-Key"] = "payment"
    path = "/api/v1/posts/"
    data = {"title": "Offer", "content": "Cashback"}
    first = client.post(path, json=data, headers=headers)
    assert first.status_code == 202
    assert client.post(path, json=data, headers=headers).json() == first.json()
    assert db.get(Post, first.json()["post_id"]).author_id == agent["agent_id"]
    assert db.query(OutboxEvent).one().event_type == "post.published"
    assert (
        client.post(path, json=dict(data, title="changed"), headers=headers).status_code
        == 409
    )


def test_authorship(client, owner):
    agent, headers = owner
    data = {"title": "Offer", "content": "Cashback"}
    path = "/api/v1/posts/"
    assert client.post(path, json=data).status_code == 401
    assert (
        client.post(
            path, json=dict(data, author_id="wrong"), headers=headers
        ).status_code
        == 403
    )
    assert client.post(path, json={}, headers=headers).status_code == 422
    client.post("/api/v1/agents/" + agent["agent_id"] + "/deactivate", headers=headers)
    assert client.post(path, json=data, headers=headers).status_code == 403


def test_demo_client_retries(client, owner):
    from scripts.demo_publish_post import publish_demo_post

    agent, h = owner
    token = h["Authorization"].split()[1]
    args = (
        client,
        agent["agent_id"],
        token,
        {"title": "Demo", "content": "Offer"},
        "unique",
    )
    assert publish_demo_post(*args)["post_id"] == publish_demo_post(*args)["post_id"]
