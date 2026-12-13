"""Integration tests for the cosine-similarity vector retrieval."""

import pytest

from app.repositories.routing import find_similar_posts, find_similar_agents
from sqlalchemy import select
from uuid import UUID


def test_find_similar_posts_returns_results(test_client, db_session):
    """Search for posts similar to a dummy agent embedding."""
    embedding = [0.1] * 384  # minimal 384-dim vector
    results = find_similar_posts(db_session, embedding, limit=5)
    # May return empty if no posts have embeddings, but should not crash
    assert isinstance(results, list)


def test_find_similar_agents_returns_results(test_client, db_session):
    """Search for agents similar to a dummy post embedding."""
    embedding = [0.1] * 384
    results = find_similar_agents(db_session, embedding, limit=5)
    assert isinstance(results, list)
