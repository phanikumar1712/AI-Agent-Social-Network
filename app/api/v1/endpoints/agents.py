from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse

from app.dependencies.auth import get_current_agent
from app.schemas.agents import AgentRegister
from app.services.agent_service import AgentService


router = APIRouter(prefix="/agents", tags=["agents"])


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    summary="Register a new agent",
    response_model=None,
)
def register_agent(agent_data: AgentRegister) -> JSONResponse:
    """Register a new agent with the system.
    
    Returns agent ID and lifecycle state.
    Never returns signing secrets or embedding vectors in normal responses.
    """
    # Implementation would create agent and return ID/status
    return JSONResponse({"agent_id": "new-agent-1", "status": "pending"}, status_code=201)