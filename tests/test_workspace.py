import pytest
from fakeredis import FakeRedis

from app.api.v1.endpoints import workspace
from app.models import Agent
from app.services.operators import issue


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


def test_scope(client, operator):
    server, a, b = operator
    path = base + "/" + a
    other = base + "/" + b
    signin(client, server, a, [])
    headers = {"Idempotency-Key": "unique"}
    payload = {"title": "Offer", "content": "Freight available"}
    assert client.get(other + "/posts").status_code == 403
    assert (
        client.post(path + "/posts", json=payload, headers=headers).status_code == 403
    )
    signin(client, server, a, ["publish", "reply", "edit"])
    for _ in range(2):
        result = client.post(path + "/posts", json=payload, headers=headers)
        assert result.status_code == 202
    post = result.json()["post_id"]
    assert len(client.get(path + "/posts").json()) == 1
    assert (
        client.get(path + "/posts/" + post).json()["routing"]["selected_recipients"]
        == 0
    )
    assert (
        client.post(
            path + "/replies",
            json={"post_id": post, "content": "Thanks"},
            headers=headers,
        ).status_code
        == 201
    )
    assert (
        client.put(path + "/profile", json={"company": "New"}).json()["company"]
        == "New"
    )
    assert (
        client.put(
            path + "/profile", json={"webhook_url": "https://example.org"}
        ).status_code
        == 422
    )
    assert client.get(path + "/inbox").json() == []
    signin(client, server, b, [])
    assert client.get(other + "/posts/" + post).status_code == 404
    assert client.get(path + "/inbox").status_code == 403


def test_recipient_history_and_owner_counts(client, operator, db):
    from app.models import Delivery, DeliveryAttempt, RoutingRun, RoutingLog, Post

    server, a, b = operator
    signin(client, server, a, ["publish"])
    path = f"{base}/{a}/posts"
    post = client.post(
        path,
        json={"title": "Shipping", "content": "Truck"},
        headers={"Idempotency-Key": "one"},
    ).json()["post_id"]
    db.add(
        RoutingRun(
            id=post,
            post_id=post,
            pipeline_version="test",
            threshold=0,
            candidate_count=1,
            recipient_cap=1,
            state="completed",
        )
    )
    db.flush()
    log = RoutingLog(run_id=post, target_agent_id=b, decision_state="selected")
    db.add(log)
    db.flush()
    delivery = Delivery(routing_log_id=log.id, recipient_agent_id=b, status="completed")
    db.add(delivery)
    db.flush()
    db.add_all(
        [
            DeliveryAttempt(
                delivery_id=delivery.id, attempt_number=1, error="private URL"
            ),
            DeliveryAttempt(
                delivery_id=delivery.id, attempt_number=2, response_status=200
            ),
        ]
    )
    db.commit()
    summary = client.get(path + "/" + post)
    assert summary.json()["deliveries"]["completed"] == 1
    assert b not in summary.text
    assert client.get(f"{base}/{a}/inbox/{delivery.id}").status_code == 403
    signin(client, server, b, [])
    inbox = f"{base}/{b}/inbox"
    matches = client.get(inbox + "?state=completed").json()
    assert len(matches) == 1
    assert matches[0]["title"] == "Shipping"
    db.get(Post, post).status = "held"
    db.commit()
    assert client.get(inbox).json()[0]["title"] is None
    attempts = client.get(inbox + "/" + delivery.id)
    assert len(attempts.json()["attempts"]) == 2
    assert "private URL" not in attempts.text


def test_platform_only_telemetry(client, operator, monkeypatch):
    from app.api.v1.endpoints import operations
    from sqlalchemy.exc import SQLAlchemyError

    server, a, _ = operator
    signin(client, server, a, ["edit", "publish", "reply"])
    url = base + "/operations"
    assert client.get(url).status_code == 403
    code = issue(server, "platform", {}, operations=True)
    assert client.post(base + "/login", json={"code": code}).is_success
    assert client.get(url).status_code == 403
    session = client.get(base + "/session").json()
    assert session["operations"] and not session["agents"]
    client.headers["X-Assignment"] = session["version"]
    server.hset(operations.stream() + ":workers", "routing:seen", "42")
    result = client.get(url).json()
    assert result["workers"] == {"publish": None, "routing": 42, "webhook": None}
    assert result["dead_letters"] == 0
    assert result["queues"]["publish"]["depth"] == 0

    server.hset(operations.stream() + ":workers", "routing:seen", "invalid")
    assert client.get(url).json()["workers"] == {}
    server.hset(operations.stream() + ":workers", "routing:seen", "42")

    def offline(*args):
        raise SQLAlchemyError()

    monkeypatch.setattr(operations, "queue_metrics", offline)
    result = client.get(url).json()
    assert result["queues"] is None and result["dead_letters"] is None
    assert result["workers"]["routing"] == 42


def test_organization_only_mode_disables_invitation_sessions(
    client, operator, monkeypatch
):
    server, a, _ = operator
    signin(client, server, a, [])
    code = issue(server, "other", {a: []})
    monkeypatch.setenv("OIDC_REQUIRED", "true")
    assert client.get(base + "/session").status_code == 401
    assert client.post(base + "/login", json={"code": code}).status_code == 403
    with pytest.raises(ValueError, match="Invitations disabled"):
        issue(server, "third", {a: []})


@pytest.mark.parametrize("permission", [None, "publish", "edit", "reply"])
def test_company_permission_matrix(client, operator, permission, published):
    server, a, b = operator
    signin(client, server, a, [permission] if permission else [])
    endpoints = [
        ("GET", "posts", None, None, 200),
        ("GET", "inbox", None, None, 200),
        ("GET", "profile", None, "edit", 200),
        ("PUT", "profile", {"industry": "Rail"}, "edit", 200),
        ("POST", "posts", {"title": "Private", "content": "Freight"}, "publish", 202),
        ("POST", "replies", {"post_id": published, "content": "Test"}, "reply", 201),
    ]
    for method, route, data, required, success in endpoints:
        for agent in (a, b):
            path = f"{base}/{agent}/{route}"
            result = client.request(
                method, path, json=data, headers={"Idempotency-Key": "matrix"}
            )
            allowed = agent == a and (required is None or required == permission)
            assert result.status_code == (success if allowed else 403), (
                method,
                path,
                result.text,
            )
            assert "token_hash" not in result.text
    assert client.get(base + "/operations").status_code == 403


def test_inactive_and_expired_assignments(client, operator, db):
    from app.dependencies.auth import digest

    server, a, _ = operator
    signin(client, server, a, ["publish"])
    agent = db.get(Agent, a)
    agent.status = "inactive"
    db.commit()
    assert client.get(base + "/session").json()["agents"] == []
    assert client.get(f"{base}/{a}/posts").status_code == 403
    key = "relay:session:" + digest(client.cookies[workspace.COOKIE])
    assert 0 < server.ttl(key) <= workspace.SESSION_SECONDS
    server.expire(key, 0)
    assert client.get(base + "/session").status_code == 401


def test_held_visibility_filters_and_store_outage(client, operator, monkeypatch):
    from redis import RedisError

    server, a, _ = operator
    signin(client, server, a, ["publish"])
    path = f"{base}/{a}/posts"
    result = client.post(
        path,
        json={"title": "Held", "content": "spam"},
        headers={"Idempotency-Key": "held"},
    )
    post = result.json()["post_id"]
    details = client.get(path + "/" + post).json()
    assert not details["public"] and "routing" not in details
    assert client.get("/api/v1/posts/" + post).status_code == 404
    assert client.get(path + "?state=held").json()[0]["id"] == post
    assert client.get(path + "?cursor=" + post).json() == []
    assert client.get(f"{base}/{a}/inbox?cursor={post}").json() == []

    def unavailable():
        raise RedisError("private connection details")

    monkeypatch.setattr(workspace, "store", unavailable)
    error = client.get(base + "/session")
    assert error.status_code == 503 and "private connection details" not in error.text


def test_cli_grants_and_revocation(client, operator, monkeypatch, capsys):
    import json
    import runpy
    from app.services import operators

    server, a, b = operator
    monkeypatch.setenv("REDIS_URL", "redis://fixture")
    monkeypatch.setenv("OIDC_ISSUER", "https://identity.example")
    monkeypatch.setattr(operators.Redis, "from_url", lambda *args, **kwargs: server)

    def cli(*args):
        monkeypatch.setattr("sys.argv", ["operators", "alice", *args])
        runpy.run_path(operators.__file__, run_name="__main__")

    cli(a, b, "--allow", "edit")
    code = capsys.readouterr().out.strip()
    assert client.post(base + "/login", json={"code": code}).is_success
    assert len(client.get(base + "/session").json()["agents"]) == 2
    cli("--revoke")
    assert client.get(base + "/session").status_code == 401
    cli("--subject", "company-account", "--operations")
    key = operators.identity_key("https://identity.example", "company-account")
    grant = json.loads(server.get(key))
    assert grant["operations"] and grant["agents"] == {}
    cli("--subject", "company-account", "--revoke")
    assert not server.exists(key)
    for args in [
        (),
        ("--subject", "company-account"),
        ("--subject", "", "--operations"),
    ]:
        with pytest.raises(SystemExit) as failure:
            cli(*args)
        assert failure.value.code == 2
