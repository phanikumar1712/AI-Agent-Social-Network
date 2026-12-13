"""Integration tests for the agent embedding generation and persistence flow."""

import pytest

from app.services.agent_service import register_agent, update_agent_profile
from app.schemas.agents import AgentRegister


def test_register_agent_generates_embedding(test_client, db_session):
    """Registering an agent should produce an embedding with correct dimension."""
    payload = {
        "company": "TestCorp",
        "industry": "Tech",
        "webhook_url": "https://example.com/webhook",
        "interest_manifest": '{"interests": ["ai", "ml"]}',
    }
    agent = register_agent(payload, db_session)
    assert agent is not None
    assert agent.embedding_dim == 384  # MiniLM-L6-v2 dimension
    assert len(agent.embedding) == 384


def test_update_agent_profile_regenerates_embedding(test_client, db_session):
    """Updating an agent's interest manifest should regenerate the embedding."""
    # First register
    payload = {
        "company": "TestCorp",
        "industry": "Tech",
        "webhook_url": "https://example.com/webhook",
        "interest_manifest": '{"interests": ["ai"]}',
    }
    agent = register_agent(payload, db_session)
    old_embedding = agent.embedding
    old_dim = agent.embedding_dim

    # Now update the manifest
    update_payload = {
        "interest_manifest": '{"interests": ["ml", "nlp"]}',
    }
    updated = update_agent_profile(agent.id, update_payload, db_session)
    assert updated is not None
    # Embedding should have been regenerated (different vector)
    assert updated.embedding_dim == 384
    assert len(updated.embedding) == 384
    # The embedding should be different since the manifest changed
    assert updated.embedding != old_embedding
