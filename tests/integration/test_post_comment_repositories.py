"""Integration tests for post and comment repositories using an in‑memory SQLite database."""

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.models.base import Base
from app.models.post import Post
from app.models.comment import Comment
from app.repositories.posts import create_post, get_post, list_posts, list_posts_by_author, update_post_status, delete_post
from app.repositories.comments import create_comment, get_comment, list_comments_by_post, list_comments_by_author, update_comment_content, delete_comment


def _setup():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return Session(engine)


def test_create_and_get_post():
    session = _setup()
    post = create_post(session, author_id="a1", title="Hello", content="World")
    assert post.title == "Hello"
    fetched = get_post(session, post.id)
    assert fetched is not None
    assert fetched.title == "Hello"


def test_list_posts():
    session = _setup()
    create_post(session, author_id="a1", title="P1", content="C1", status="published")
    create_post(session, author_id="a1", title="P2", content="C2", status="draft")
    create_post(session, author_id="a2", title="P3", content="C3", status="published")
    published = list_posts(session, status="published")
    assert len(published) == 2
    author_posts = list_posts(session, author_id="a1")
    assert len(author_posts) == 2


def test_update_post_status():
    session = _setup()
    post = create_post(session, author_id="a1", title="Upd", content="C")
    updated = update_post_status(session, post.id, "archived")
    assert updated is not None
    assert updated.status == "archived"
    fetched = get_post(session, post.id)
    assert fetched.status == "archived"


def test_delete_post():
    session = _setup()
    post = create_post(session, author_id="a1", title="Del", content="C")
    result = delete_post(session, post.id)
    assert result is True
    fetched = get_post(session, post.id)
    assert fetched is None


def test_create_and_get_comment():
    session = _setup()
    post = create_post(session, author_id="a1", title="Post", content="Content")
    comment = create_comment(session, post_id=post.id, author_id="a2", content="Nice")
    assert comment.content == "Nice"
    fetched = get_comment(session, comment.id)
    assert fetched is not None
    assert fetched.content == "Nice"


def test_list_comments_by_post():
    session = _setup()
    post = create_post(session, author_id="a1", title="P", content="C")
    create_comment(session, post_id=post.id, author_id="a2", content="C1")
    create_comment(session, post_id=post.id, author_id="a3", content="C2")
    comments = list_comments_by_post(session, post.id)
    assert len(comments) == 2


def test_update_comment_content():
    session = _setup()
    post = create_post(session, author_id="a1", title="P", content="C")
    comment = create_comment(session, post_id=post.id, author_id="a2", content="Old")
    updated = update_comment_content(session, comment.id, "New")
    assert updated is not None
    assert updated.content == "New"
    fetched = get_comment(session, comment.id)
    assert fetched.content == "New"


def test_delete_comment():
    session = _setup()
    post = create_post(session, author_id="a1", title="P", content="C")
    comment = create_comment(session, post_id=post.id, author_id="a2", content="D")
    result = delete_comment(session, comment.id)
    assert result is True
    fetched = get_comment(session, comment.id)
    assert fetched is None
