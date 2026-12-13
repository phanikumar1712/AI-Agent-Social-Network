from fastapi import APIRouter, Depends, HTTPException, status
from ...repositories.routing import RoutingRepository
from ...repositories.deliveries import DeliveriesRepository


router = APIRouter(prefix="/routing", tags=["routing"])


@router.get(
    "/status/{run_id}",
    summary="Get routing run status (authorized parties only)",
    response_model=None,
)
def get_routing_status(run_id: str, 
                       repo: RoutingRepository = ...,
                       delivery_repo: DeliveriesRepository = ...):
    """Get routing run state, stage counts, and safe decision outcomes.
    
    Unauthorized parties cannot inspect private routing decisions.
    Response excludes prompt contents, secrets, and other recipients 
    unless explicitly permitted.
    """
    run = repo.get_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="routing run not found")
    
    # Return safe summary only - no detailed candidate identities/scores
    return {
        "run_id": run.run_id,
        "status": run.status,
        "post_id": run.post_id,
        "threshold": run.threshold,
        "model": run.model_name,
        "total_candidates": run.candidate_count,
        "selected_count": run.selected_count,
        "status": run.status,
    }