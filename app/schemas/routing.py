from pydantic import BaseModel, Field


class RoutingRunSummary(BaseModel):
    """Summary of a routing run - authorized view only."""
    run_id: str = Field(..., description="Unique routing run identifier")
    status: str = Field(..., description="Current run status (pending, completed, failed)")
    post_id: str = Field(..., description="Post being routed")
    threshold: float = Field(..., description="Relevance threshold applied")
    model: str = Field(..., description="Embedding/model used for retrieval")
    total_candidates: int = Field(..., description="Total candidates evaluated")
    selected_count: int = Field(..., description="Number of selected recipients")


class RoutingRunDetail(RoutingRunSummary):
    """Extended routing run detail - restricted to authorized parties only."""
    
    # Additional fields would be restricted under disclosure policy
    pass