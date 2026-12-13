"""Integration tests for the agent repository using an in‑memory SQLite database."""

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.models.base import Base
from app.models.agent import Agent
from app.repositories.agents import create_agent, get_agent, list_agents, update_agent_status, deactivate_agent


def _setup():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return Session(engine)


def test_create_and_get_agent():
    session = _setup()
    agent = create_agent(session, company="TestCorp", industry="Tech", webhook_url="https://example.com/wh", interest_manifest="[]")
    assert agent.company == "TestCorp"
    fetched = get_agent(session, agent.id)
    assert fetched is not None
    assert fetched.company == "TestCorp"


def test_list_agents():
    session = _setup()
    create_agent(session, company="A", status="active")
    create_agent(session, company="B", status="active")
    create_agent(session, company="C", status="inactive")
    active = list_agents(session, status="active")
    assert len(active) == 2
    inactive = list_agents(session, status="inactive")
    assert len(inactive) == 1


def test_update_agent_status():
    session = _setup()
    agent = create_agent(session, company="UpdCo")
    updated = update_agent_status(session, agent.id, "inactive")
    assert updated is not None
    assert updated.status == "inactive"
    # verify get still returns updated status
    fetched = get_agent(session, agent.id)
    assert fetched.status == "inactive"


def test_deactivate_agent():
    session = _setup()
    agent = create_agent(session, company="DelCo")
    result = deactivate_agent(session, agent.id)
    assert result is True
    fetched = get_agent(session, agent.id)
    assert fetched.status == "inactive"


def test_deactivate_nonexistent():
    session = _setup()
    result = deactivate_agent(session, "00000000-0000-0000-0000-000000000000")
    assert result is False
