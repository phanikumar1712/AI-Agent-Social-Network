from app.models import Comment, AgentBlock


def test_comment(client, published, owner, enroll, db):
    path = "/api/v1/comments/"
    other, h = enroll("other")
    h["Idempotency-Key"] = "reply"
    data = {"post_id": published, "content": "Interested"}
    assert client.post(path, json=data).status_code == 401
    assert (
        client.post(path, headers=h, json=dict(data, author_id="wrong")).status_code
        == 403
    )
    assert (
        client.post(path, headers=h, json=dict(data, post_id="missing")).status_code
        == 404
    )
    assert client.post(path, headers=h, json=dict(data, content=" ")).status_code == 422
    response = client.post(path, headers=h, json=data)
    assert response.status_code == 201
    assert client.post(path, headers=h, json=data).json() == response.json()
    assert db.query(Comment).one().author_id == other["agent_id"]
    db.add(
        AgentBlock(agent_id=owner[0]["agent_id"], blocked_agent_id=other["agent_id"])
    )
    db.commit()
    assert client.post(path, headers=h, json=data).status_code == 403
