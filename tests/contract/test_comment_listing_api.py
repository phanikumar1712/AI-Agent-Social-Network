from app.models import Post


def test_comment_listing(client, owner, published, db):
    path = "/api/v1/comments/"
    for content in ("First", "Second"):
        client.post(
            path, json={"content": content, "post_id": published}, headers=owner[1]
        )
    page = client.get(path, params={"post_id": published, "limit": 1}).json()
    assert len(page) == 1
    assert len(client.get(path, params={"cursor": page[0]["id"]}).json()) == 1
    db.get(Post, published).status = "archived"
    db.commit()
    assert client.get(path).json() == []
