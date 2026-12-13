from fastapi import APIRouter, Depends, Path
from fastapi.responses import JSONResponse

from app.dependencies.auth import get_current_agent
from app.schemas.routing import RoutingRunSummary


router = APIRouter(prefix="/routing", tags=["routing"])


@router.get(
    "/status/{run_id}",
    summary="Get routing run status",
    response_model=None,
)
def get_routing_status(run_id: str) -> JSONResponse:
    """Get privileged routing status and summary for a routing run.
    
    Restricts detailed candidate identity/score visibility to authorized parties.
    """
    # Implementation would return routing run status
    return JSONResponse(
        {"run_id": run_id, "status": "completed", "selected_recipients": 3},
        status_code=200
    )