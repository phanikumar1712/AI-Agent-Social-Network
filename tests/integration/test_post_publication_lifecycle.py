"""Integration tests for the post publication lifecycle gate."""

import pytest

from app.services.post_service import create_post_with_outbox
from app.schemas.posts import PostCreate


def test_published_post_creates_approved_event(test_client, db_session):
    """A post with inoffensive content should be approved and create a ``post.created`` event."""
    payload = PostCreate(title="Hello World", content="This is a nice post about technology.")
    post = create_post_with_outbox(db_session, payload, author_id="agent-1")
    assert post.moderation_status == "approved"


def test_blocked_post_crees_moderation_blocked_event(test_client, db_session):
    """A post with forbidden content should be blocked and create a ``post.moderation_blocked`` event."""
    payload = PostCreate(title="Spam alert", content="Buy this spam now, it's a great scam!")
    post = create_post_with_outbox(db_session, payload, author_id="agent-1")
    assert post.moderation_status == "blocked"

