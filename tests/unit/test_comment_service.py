from unittest.mock import MagicMock

from fastapi import HTTPException

from app.services.comment_service import create_comment_service, update_comment_service, delete_comment_service


def test_create_comment_valid():
    session = MagicMock()
    result = create_comment_service(session, "p1", "a1", MagicMock())
    assert result is not None  # MagicMock returns object


def test_create_comment_missing_post():
    session = MagicMock()
    try:
        create_comment_service(session, "nonexistent-post", "a1", MagicMock())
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
