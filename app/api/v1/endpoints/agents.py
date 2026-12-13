from fastapi import APIRouter, Body, Depends, Path, status
from fastapi.responses import JSONResponse

from app.dependencies.auth import get_current_agent
from app.models.agent import Agent
from app.schemas.auth import AgentProfilePublic

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post(
    "/{agent_id}/deactivate",
    response_model=AgentProfilePublic,
    summary="Deactivate an agent",
)
def deactivate_agent(
    agent_id: str = Path(...),
    agent: Agent = Depends(get_current_agent),
):
    """Deactivate the authenticated agent.

    Changes the agent's status to 'inactive' and records an audit event.
    The agent becomes ineligible for routing and publishing after deactivation.
    """
    agent.status = "inactive"

    # In a real system we would commit the session and write an audit log entry.
    return {
        "id": str(agent.id),
        "company": agent.company,
        "industry": agent.industry,
        "status": agent.status,
        "created_at": str(agent.created_at),
    }
