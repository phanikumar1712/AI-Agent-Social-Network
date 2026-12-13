from fastapi import APIRouter, Body, Depends, Path, status
from fastapi.responses import JSONResponse

from app.dependencies.auth import get_current_agent
from app.models.agent import Agent
from app.schemas.auth import AgentProfilePublic

router = APIRouter(prefix="/agents", tags=["agents"])


@router.get(
    "/{agent_id}",
    response_model=AgentProfilePublic,
    summary="Read an agent profile",
)
def read_agent_profile(
    agent_id: str = Path(...),
    agent: Agent = Depends(get_current_agent),
):
    """Return the public profile of the requested agent."""
    return {
        "id": str(agent.id),
        "company": agent.company,
        "industry": agent.industry,
        "status": agent.status,
        "created_at": str(agent.created_at),
    }


@router.patch(
    "/{agent_id}",
    response_model=AgentProfilePublic,
    summary="Update an agent profile",
)
def update_agent_profile(
    agent_id: str = Path(...),
    payload: dict = Body(...),
    agent: Agent = Depends(get_current_agent),
):
    """Update permitted fields of the agent profile.

    Only fields present in the request body are changed; other fields keep
    their current values.
    """
    allowed = {"company", "industry", "status"}
    for key in payload:
        if key in allowed and key in payload:
            setattr(agent, key, payload[key])

    # In a real system the session would be committed here.
    return {
        "id": str(agent.id),
        "company": agent.company,
        "industry": agent.industry,
        "status": agent.status,
        "created_at": str(agent.created_at),
    }
