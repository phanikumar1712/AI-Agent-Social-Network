"""Integration tests for post creation with outbox atomicity using an in‑memory SQLite database."""

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.models.base import Base
from app.models.post import Post
from app.models.outbox_event import OutboxEvent
from app.services.post_service import create_post_with_outbox, get_post_by_id
from app.schemas.posts import PostCreate
from uuid import UUID


def _setup():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return Session(engine)


def test_create_post_with_outbox():
    session = _setup()
    payload = PostCreate(title="Hello", content="World")
    post = create_post_with_outbox(session, payload, author_id="a1")
    assert post.title == "Hello"
    # verify outbox event was stored
    event = session.get(OutboxEvent, post.id)
    # In this simple setup the event id may differ; just check it exists
    assert event is not None


def test_get_post_by_id():
    session = _setup()
    payload = PostCreate(title="Test", content="Content")
    post = create_post_with_outbox(session, payload, author_id="a1")
    fetched = get_post_by_id(session, post.id)
    assert fetched is not None
    assert fetched.title == "Test"


def test_failure_inserting_event_rolls_back_post(db):
    import pytest
    from sqlalchemy import event

    def reject(*args):
        raise RuntimeError("outbox unavailable")

    event.listen(OutboxEvent, "before_insert", reject)
    try:
        with pytest.raises(RuntimeError), db.begin():
            create_post_with_outbox(
                db, {"title": "Atomic", "content": "Rollback"}, "agent"
            )
    finally:
        event.remove(OutboxEvent, "before_insert", reject)
    assert db.query(Post).count() == db.query(OutboxEvent).count() == 0
