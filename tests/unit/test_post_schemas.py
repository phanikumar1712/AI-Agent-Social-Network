from app.schemas.posts import PostCreate, PostDetail, PostListItem
from pydantic import ValidationError
from datetime import datetime


def test_post_create_valid():
    data = {"title": "Hello", "content": "World", "expires_at": "2025-12-31T23:59:59"}
    obj = PostCreate(**data)
    assert obj.title == "Hello"


def test_post_create_empty_title():
    try:
        PostCreate(title="", content="World")
        assert False, "Should have raised"
    except ValidationError:
        pass


def test_post_detail_fields():
    data = {
        "id": "123",
        "title": "Hello",
        "content": "World",
        "status": "published",
        "author_id": "agent-1",
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00",
    }
    obj = PostDetail(**data)
    assert obj.id == "123"
    assert obj.status == "published"


def test_post_list_item_minimal():
    data = {"id": "1", "title": "Hi", "status": "draft", "created_at": "2024-01-01T00:00:00"}
    obj = PostListItem(**data)
    assert obj.title == "Hi"
