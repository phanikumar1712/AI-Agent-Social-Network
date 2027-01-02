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
