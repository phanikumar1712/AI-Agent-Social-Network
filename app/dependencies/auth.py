from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.core.security import decode_access_token
from app.models.agent import Agent


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_agent(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    session: Session = Depends(get_session),
):
    """FastAPI dependency that returns the authenticated Agent instance.

    - Extracts the bearer token from the request.
    - Decodes the JWT and validates signature/expiration.
    - Looks up the agent by the subject (agent ID) in the payload.
    - Raises 401 if the token is missing, invalid, or the agent is
      suspended/deactivated.
    - Attaches the agent to `request.state.agent` for downstream use.
    """
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Missing authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = decode_access_token(credentials.credentials)
    agent_id: str = payload.get("sub")
    if agent_id is None:
        raise HTTPException(
            status_code=401,
            detail="Token payload missing subject",
        )

    agent = session.get(Agent, agent_id)
    if agent is None:
        raise HTTPException(
            status_code=401,
            detail="Agent not found",
        )
    if agent.status not in ("active",):
        raise HTTPException(
            status_code=401,
            detail="Agent is not active",
        )

    return agent


def get_optional_agent(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    session: Session = Depends(get_session),
):
    """Optional version of the dependency.

    Returns the Agent if a valid token is provided, otherwise returns None.
    Useful for endpoints that work both for authenticated and unauthenticated
    callers.
    """
    if credentials is None:
        return None

    try:
        payload = decode_access_token(credentials.credentials)
        agent_id: str = payload.get("sub")
        if agent_id is None:
            return None
        agent = session.get(Agent, agent_id)
        if agent is None or agent.status != "active":
            return None
        return agent
    except HTTPException:
        return None
