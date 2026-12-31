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


def test_filter_before_limit(db):
    from app.models import Agent, Post, AgentBlock, AgentPreference
    from app.repositories.routing import candidates

    for name in ("author", "blocked", "disabled", "inactive", "eligible"):
        db.add(
            Agent(
                id=name,
                company=name,
                industry="retail",
                interest_manifest=name,
                embedding=[1.0] * 384,
                embedding_dim=384,
                embedding_model="v1",
                webhook_url=f"https://example.com/{name}",
                status="inactive" if name == "inactive" else "active",
            )
        )
    db.add(AgentBlock(agent_id="blocked", blocked_agent_id="author"))
    db.add(AgentPreference(agent_id="disabled", allowed_channels=[]))
    post = Post(
        author_id="author",
        embedding=[1.0] * 384,
        embedding_model="v1",
        embedding_dim=384,
    )
    assert [row.id for row, _ in candidates(db, post, 1)] == ["eligible"]
