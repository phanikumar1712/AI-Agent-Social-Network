from app.routing.pipeline import route


def test_routing_status(db, published, owner, enroll, client):
    path = "/api/v1/routing/status/" + published
    h = owner[1]
    assert client.get(path, headers=h).json()["status"] == "pending"
    route(db, published)
    db.commit()
    assert client.get(path, headers=h).json() == {
        "run_id": published,
        "status": "completed",
        "selected_recipients": 0,
    }
    assert client.get(path).status_code == 401
    assert client.get(path, headers=enroll("other")[1]).status_code == 403
