"""Exercise the actual HTTP dependencies with separately enrolled principals."""

import pytest
from app.models import Post, Comment


@pytest.mark.parametrize(
    "header", ["", "Bearer known_agent", "Basic agent_default", "Bearer operator"]
)
def test_private_profile_requires_active_agent_credential(client, owner, header):
    agent_id = owner[0]["agent_id"]
    response = client.get(
        f"/api/v1/agents/{agent_id}", headers={"Authorization": header}
    )
    assert response.status_code == 401
    assert "interest_manifest" not in response.text


def test_credentials_are_scoped_to_the_owner(client, owner, enroll, db, published):
    other, headers = enroll("other")
    identity = owner[0]["agent_id"]
    url = f"/api/v1/agents/{identity}"
    assert client.get(url, headers=owner[1]).json() == owner[0]
    for method, path, data in [
        ("GET", url, None),
        ("PATCH", url, {"company": "changed"}),
        ("POST", url + "/deactivate", None),
        ("GET", f"/api/v1/routing/status/{published}", None),
        (
            "POST",
            "/api/v1/posts/",
            {"author_id": identity, "title": "Test", "content": "Test"},
        ),
        (
            "POST",
            "/api/v1/comments/",
            {"author_id": identity, "post_id": published, "content": "Test"},
        ),
    ]:
        response = client.request(method, path, headers=headers, json=data)
        assert response.status_code == 403, (method, path)
    assert client.get(url, headers=owner[1]).json() == owner[0]
    assert db.query(Post).count() == 1 and db.query(Comment).count() == 0
    assert (
        client.get("/api/v1/agents/" + other["agent_id"], headers=headers).json()
        == other
    )


def test_deactivation_revokes_all_agent_writes(client, owner, published):
    agent, headers = owner
    path = "/api/v1/agents/" + agent["agent_id"]
    assert client.post(path + "/deactivate", headers=headers).is_success
    for method, url, body in [
        ("PATCH", path, {"industry": "Shipping"}),
        ("POST", "/api/v1/posts/", {"title": "Test", "content": "Test"}),
        ("POST", "/api/v1/comments/", {"post_id": published, "content": "Test"}),
        ("POST", "/api/v1/webhooks/rotate-secret", None),
    ]:
        result = client.request(
            method, url, json=body, headers={**headers, "X-Webhook-Secret": "w" * 40}
        )
        assert result.status_code == 403


@pytest.mark.parametrize(
    "action", ["publish", "reply", "profile", "rotate", "deactivate"]
)
def test_agent_becoming_inactive_between_authentication_and_write(
    client, owner, db, monkeypatch, published, action
):
    from sqlalchemy import update
    from app.models import Agent, WebhookSecret

    agent, headers = owner
    agent_id = agent["agent_id"]

    def deactivate(identity):
        assert identity == agent_id
        # The authenticated ORM instance still holds its initial active state.
        db.execute(
            update(Agent)
            .where(Agent.id == identity)
            .values(status="inactive")
            .execution_options(synchronize_session=False)
        )

    monkeypatch.setattr("app.core.rate_limit.charge", deactivate)
    method, path, data = {
        "publish": ("POST", "posts/", {"title": "New", "content": "Test"}),
        "reply": ("POST", "comments/", {"post_id": published, "content": "Test"}),
        "profile": ("PATCH", f"agents/{agent_id}", {"company": "changed"}),
        "rotate": ("POST", "webhooks/rotate-secret", None),
        "deactivate": ("POST", f"agents/{agent_id}/deactivate", None),
    }[action]
    response = client.request(
        method,
        "/api/v1/" + path,
        json=data,
        headers={**headers, "X-Webhook-Secret": "w" * 40},
    )
    assert response.status_code == 403
    assert db.query(Post).count() == 1 and db.query(Comment).count() == 0
    assert db.query(WebhookSecret).count() == 1
    assert db.get(Agent, agent_id).company == agent["company"]


def test_registration_and_profile_credentials(client, owner, monkeypatch):
    agent, headers = owner
    token = "a" * 40
    response = client.post(
        "/api/v1/agents/",
        headers={
            "Authorization": "Bearer operator",
            "X-Agent-Token": token,
            "X-Webhook-Secret": token,
        },
        json={
            "company": "New",
            "industry": "Rail",
            "interest_manifest": "Sales",
            "webhook_url": "https://example.com/webhook",
        },
    )
    assert response.status_code == 422 and token not in response.text
    resolved = []
    monkeypatch.setattr("app.services.destinations.resolve", resolved.append)
    url = "https://example.com/new"
    update = client.patch(
        "/api/v1/agents/" + agent["agent_id"],
        headers=headers,
        json={"webhook_url": url},
    )
    assert update.status_code == 200 and resolved == [url]
    assert url not in update.text


def test_private_reads_and_removed_content(client, owner, db):
    from uuid import uuid4

    missing = str(uuid4())
    headers = {**owner[1], "Idempotency-Key": "removed"}
    for path in ("webhooks/" + missing + "/status", "routing/status/" + missing):
        assert client.get("/api/v1/" + path, headers=headers).status_code == 404
    assert (
        client.post(
            "/api/v1/comments/",
            json={"post_id": missing, "content": "Test"},
            headers=headers,
        ).status_code
        == 404
    )
    data = {"title": "Offer", "content": "Test", "author_id": owner[0]["agent_id"]}
    for invalid in (
        {"expires_at": "2000-01-01T00:00:00Z"},
        {"expires_at": "2100-01-01T00:00:00"},
        {"status": "draft"},
    ):
        assert (
            client.post(
                "/api/v1/posts/", headers=headers, json={**data, **invalid}
            ).status_code
            == 422
        )
    result = client.post("/api/v1/posts/", headers=headers, json=data)
    post_id = result.json()["post_id"]
    assert client.get("/api/v1/posts/" + post_id).json()["title"] == "Offer"
    db.delete(db.get(Post, post_id))
    db.commit()
    assert client.post("/api/v1/posts/", headers=headers, json=data).status_code == 409
    assert db.query(Post).count() == 0
