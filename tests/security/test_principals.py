from app.dependencies.auth import get_current_agent, digest, require_registration
from app.models import Agent
from fastapi import HTTPException
import pytest


def test_fail_closed(db, monkeypatch):
    monkeypatch.delenv("REGISTRATION_TOKEN", raising=False)
    with pytest.raises(HTTPException):
        require_registration("Bearer ")
    agent = Agent(company="A", interest_manifest="test", token_hash=digest("sample"))
    db.add(agent)
    db.flush()
    assert get_current_agent(db, "Bearer sample") is agent
    agent.status = "inactive"
    for auth in ("Bearer wrong", "Bearer sample", ""):
        with pytest.raises(HTTPException):
            get_current_agent(db, auth)
