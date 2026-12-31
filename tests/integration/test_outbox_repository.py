from app.repositories.outbox import claim


def test_claim_does_not_commit(db, published):
    event = claim(db)
    assert event.aggregate_id == published
    event.status = "processing"
    db.rollback()
    assert claim(db).status == "pending"
