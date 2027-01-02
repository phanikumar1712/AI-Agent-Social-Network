import hashlib
import hmac
import os
from typing import Annotated
from fastapi import Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.database import get_session
from app.models import Agent

Database = Annotated[Session, Depends(get_session)]


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def require_registration(authorization: str = Header("")):
    expected = os.environ.get("REGISTRATION_TOKEN")
    if not expected or not hmac.compare_digest(
        authorization.encode(), f"Bearer {expected}".encode()
    ):
        raise HTTPException(401, "Registration credential required")


def get_current_agent(db: Database, authorization: str = Header("")):
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(401, "Agent credential required")
    agent = db.scalar(select(Agent).where(Agent.token_hash == digest(token)))
    if not agent:
        raise HTTPException(401, "Invalid credential")
    if agent.status != "active":
        raise HTTPException(403, "Inactive agent")
    from app.core.rate_limit import charge

    charge(agent.id)
    return agent


Principal = Annotated[Agent, Depends(get_current_agent)]


def require_owner(agent, agent_id):
    if agent.id != agent_id:
        raise HTTPException(403, "Agent identity mismatch")


def lock_active_agent(db: Session, agent: Agent):
    """Serialize mutations with deactivation, including writes without a retry key."""
    db.refresh(agent, with_for_update=True)
    if agent.status != "active":
        raise HTTPException(403, "Inactive agent")
