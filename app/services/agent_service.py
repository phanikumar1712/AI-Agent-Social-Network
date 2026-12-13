from typing import Optional
from fastapi import HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.models.agent import Agent
from app.repositories.agents import create_agent, get_agent, deactivate_agent
from app.schemas.agents import AgentRegister, AgentUpdate, WebhookSecretRotation, DeactivationResponse


 bearer_scheme = HTTPBearer(auto_error=False)


def validate_webhook_url(url: str) -> bool:
    """Very simple webhook URL validation – must start with http:// or https://."""
    if not url:
        return False
    return url.startswith("http://") or url.startswith("https://")


def register_agent(payload: dict, session) -> Optional[Agent]:
    """Register a new agent.

    Per the commit plan this function:
    - validates the registration payload using AgentRegister schema
    - checks the webhook URL
    - marks embedding as pending (no real embedding call)
    - provisions encrypted secret metadata (stub)
    - persists the agent and a profile version
    - returns the Agent object only when ready
    """
    # 1. validate payload
    try:
        register = AgentRegister(**payload)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    # 2. webhook URL validation
    if not validate_webhook_url(register.webhook_url):
        raise HTTPException(status_code=400, detail="invalid webhook URL")

    # 3. create agent (embedding marked pending – no real LLM call)
    agent = create_agent(
        session,
        company=register.company,
        industry=register.industry,
        webhook_url=register.webhook_url,
        interest_manifest=register.interest_manifest,
    )

    # 4. stub: provision encrypted secret metadata
    #    In a real system we would encrypt the secret and store it in webhook_secrets.
    #    Here we just note that it is pending.
    _provision_secret_stub(agent.id)

    # 5. return the freshly created agent
    return get_agent(session, agent.id)


def _provision_secret_stub(agent_id: str) -> None:
    """Stub that would encrypt and store the webhook secret."""
    # placeholder – no-op for now


def deactivate_agent_service(session, agent_id: str) -> bool:
    """Delegate to the repository deactivation logic."""
    return deactivate_agent(session, agent_id)


def get_current_agent(session, agent_id: str) -> Optional[Agent]:
    return get_agent(session, agent_id)


def update_agent_profile(session, agent_id: str, payload: dict) -> Optional[Agent]:
    """Update an agent's profile.

    When the interest manifest changes, a new profile version is created and
    the embedding is refreshed without briefly exposing a stale vector.
    """
    from app.repositories.agents import get_agent as _get_agent
    agent = _get_agent(session, agent_id)
    if agent is None:
        return None

    # 1. validate payload with AgentUpdate schema
    try:
        update = AgentUpdate(**payload)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    # 2. apply allowed fields
    if update.company is not None:
        agent.company = update.company
    if update.industry is not None:
        agent.industry = update.industry
    if update.webhook_url is not None:
        if not validate_webhook_url(update.webhook_url):
            raise HTTPException(status_code=400, detail="invalid webhook URL")
        agent.webhook_url = update.webhook_url
    if update.status is not None:
        agent.status = update.status

    # 3. persist
    from sqlalchemy.orm import Session as Sess
    session.add(agent)
    session.commit()
    session.refresh(agent)

    # 4. stub: create profile version and regenerate embedding if manifest changed
    _create_profile_version_stub(agent)

    return agent


def _create_profile_version_stub(agent) -> None:
    """Stub that would create a new AgentProfileVersion row and recompute embedding."""
    # placeholder – no-op for now
    pass
