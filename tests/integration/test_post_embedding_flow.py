"""Integration tests for the post embedding generation and persistence flow."""

import pytest

from app.services.post_service import create_post_with_outbox
from app.schemas.posts import PostCreate


def test_create_post_generates_embedding(test_client, db_session):
    """Creating a post should produce an embedding with correct dimension."""
    payload = PostCreate(title="Hello world", content="This is a test post.")
    post = create_post_with_outbox(db_session, payload, author_id="agent-1")
    assert post is not None
    assert post.embedding_dim == 384  # MiniLM-L6-v2 dimension
    assert len(post.embedding) == 384


def test_create_post_embedding_is_consistent(test_client, db_session):
    """Two posts with the same content should get the same embedding (deterministic)."""
    payload1 = PostCreate(title="Same title", content="Identical content here.")
    payload2 = PostCreate(title="Same title", content="Identical content here.")

    post1 = create_post_with_outbox(db_session, payload1, author_id="agent-1")
    post2 = create_post_with_outbox(db_session, payload2, author_id="agent-2")

    assert post1.embedding_dim == 384
    assert post2.embedding_dim == 384
    # Deterministic provider should produce same vector for same input
    assert post1.embedding == post2.embedding
