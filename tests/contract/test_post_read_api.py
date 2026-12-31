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
