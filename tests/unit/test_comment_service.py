from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.ext.declarative import declarative_base
from unittest.mock import MagicMock

from fastapi import HTTPException

from app.services.comment_service import create_comment_service, update_comment_service, delete_comment_service
from app.models.post import Post
from app.models.base import Base
from app.schemas.comments import CommentCreate


def test_create_comment_valid(db):
    # Create a post first since the test needs a valid post
    # The db fixture already creates tables; create a post in the db session
    post = Post(author_id=1, title="Test Post", content="Test content")
    db.add(post)
    db.commit()
    
    result = create_comment_service(db, str(post.id), "1", CommentCreate(content="test content"))
    assert result is not None


def test_create_comment_missing_post(db):
    try:
        create_comment_service(db, "nonexistent-post", "1", MagicMock())
        assert False, "Should have raised HTTPException"
    except HTTPException as exc:
        assert exc.status_code == 404


def test_update_comment_valid():
    session = MagicMock()
    result = update_comment_service(session, "c1", "New content")
    assert result is not None


def test_delete_comment_valid():
    session = MagicMock()
    result = delete_comment_service(session, "c1")
    assert result is True
