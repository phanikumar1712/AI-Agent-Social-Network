from unittest.mock import MagicMock

from fastapi import HTTPException

from app.services.agent_service import register_agent, validate_webhook_url, deactivate_agent_service, get_current_agent
from app.schemas.agents import AgentRegister


def test_validate_webhook_url():
    assert validate_webhook_url("https://example.com/wh") is True
    assert validate_webhook_url("http://example.com/wh") is True
    assert validate_webhook_url("ftp://example.com/wh") is False
    assert validate_webhook_url("") is False


def test_register_agent_invalid_payload():
    """Test that an invalid payload raises HTTPException."""
    session = MagicMock()
    try:
        register_agent({"bad": "payload"}, session)
        assert False, "Should have raised HTTPException"
    except HTTPException as exc:
        assert exc.status_code == 400


def test_register_agent_invalid_url():
    """Test that an invalid webhook URL raises HTTPException."""
    session = MagicMock()
    try:
        register_agent(
            {
                "company": "Acme",
                "industry": "Tech",
                "webhook_url": "not-a-url",
                "interest_manifest": "[]",
            },
            session,
        )
        assert False, "Should have raised HTTPException"
    except HTTPException as exc:
        assert exc.status_code == 400


def test_delegate_deactivation():
    """Test that deactivation delegates to the repository."""
    session = MagicMock()
    result = deactivate_agent_service(session, "agent-123")
    assert result is True


def test_get_current_agent():
    """Test that get_current_agent delegates to the repository."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from app.models.base import Base
    import uuid
    engine = create_engine("sqlite:///")
    Base.metadata.create_all(engine)
    session = Session(bind=engine)
    # Test with non-existent agent
    agent = get_current_agent(session, uuid.uuid4())
    assert agent is None
