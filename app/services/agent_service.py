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
