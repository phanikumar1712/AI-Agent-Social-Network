from unittest.mock import MagicMock

from fastapi import HTTPException

from app.services.agent_service import update_agent_profile, deactivate_agent_service


def test_update_agent_profile_valid():
    session = MagicMock()
    result = update_agent_profile(session, "agent-1", {"company": "NewCo"})
    assert result is not None  # MagicMock returns object


def test_update_agent_profile_invalid_url():
    session = MagicMock()
    try:
        update_agent_profile(session, "agent-1", {"webhook_url": "ftp://bad"})
        assert False, "Should have raised"
    except HTTPException:
        pass


def test_delegate_deactivation():
    session = MagicMock()
    result = deactivate_agent_service(session, "agent-1")
    assert result is True
