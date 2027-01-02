def test_list_and_read(client, owner):
    agent, h = owner
    path = "/api/v1/posts/"
    for title in ("Offer", "Another", "Spam"):
        assert (
            client.post(
                path, json={"title": title, "content": "Test"}, headers=h
            ).status_code
            == 202
        )
    first = client.get(path + "?limit=1").json()
    assert len(first) == 1
    next_page = client.get(path + "?cursor=" + first[0]["id"]).json()
    assert len(next_page) == 1
    assert {row["title"] for row in first + next_page} == {"Offer", "Another"}
    assert client.get(path + first[0]["id"]).json() == first[0]
    assert "embedding" not in first[0]
    assert client.get(path + "missing").status_code == 404
    client.post("/api/v1/agents/" + agent["agent_id"] + "/deactivate", headers=h)
    assert len(client.get(path).json()) == 2


def test_cursor_follows_time_then_id(client, db, owner):
    from datetime import datetime, timezone, timedelta
    from app.models import Post

    start = datetime.now(timezone.utc)

    def add(number, seconds):
        row = Post(
            id=f"00000000-0000-0000-0000-{number:012}",
            title="Offer",
            content="details",
            author_id=owner[0]["agent_id"],
            created_at=start + timedelta(seconds=seconds),
            status="published",
            moderation_status="approved",
        )
        db.add(row)
        db.commit()
        return row.id

    anchor = add(8, 0)
    path = "/api/v1/posts/"
    assert client.get(path).json()[0]["id"] == anchor
    later = add(1, 1)
    tied = add(2, 1)
    rows = client.get(path, params={"cursor": anchor}).json()
    assert [r["id"] for r in rows] == [later, tied]
    assert client.get(path, params={"cursor": later}).json() == rows[1:]


def test_expiration_only_checked_on_creation(client, owner, monkeypatch):
    from datetime import datetime, timezone, timedelta
    from app.api.v1.endpoints import posts

    path = "/api/v1/posts/"
    headers = {**owner[1], "Idempotency-Key": "expired-retry"}
    expiry = datetime.now(timezone.utc) + timedelta(hours=1)
    body = {"title": "Offer", "content": "details", "expires_at": expiry.isoformat()}
    first = client.post(path, headers=headers, json=body)
    assert first.status_code == 202

    class Later:
        @staticmethod
        def now(tz):
            return expiry + timedelta(seconds=1)

    monkeypatch.setattr(posts, "datetime", Later)
    replay = client.post(path, headers=headers, json=body)
    assert replay.status_code == 202 and replay.json() == first.json()
    assert client.post(path, headers=owner[1], json=body).status_code == 422
