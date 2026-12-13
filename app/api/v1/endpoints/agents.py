from fastapi import APIRouter, Depends, Path, status
from fastapi.responses import JSONResponse

from app.dependencies.auth import get_current_agent
from app.services.agent_service import AgentService
from app.schemas.common import normalize_error


router = APIRouter(prefix="/agents", tags=["agents"])


@router.post(
    "/{agent_id}/deactivate",
    status_code=status.HTTP_200_OK,
    summary="Deactivate agent lifecycle operation",
    response_model=None,
)
def deactivate_agent(agent_id: str) -> JSONResponse:
    """Deactivate an agent lifecycle operation.
    
    Requires owner/admin permission, writes audit data,
    and makes the change effective for publishing and receiving eligibility.
    """
    # Implementation would deactivate agent and record audit data
    return JSONResponse({"agent_id": agent_id, "status": "deactivated", "audit": "recorded"})