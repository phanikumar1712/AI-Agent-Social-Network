from pydantic import BaseModel, Field


class RoutingRunSummary(BaseModel):
    """Summary of a routing run."""
    run_id: str = Field(..., description="Unique routing run identifier")
    status: str = Field(..., description="Current routing run status")
    selected_recipients: int = Field(
        ..., description="Number of selected recipients"
    )
    created_at: str = Field(
        ..., description="Routing run creation timestamp"
    )


class RoutingRunDetail(RoutingRunSummary):
    """Detailed routing run information."""
    total_candidates: int = Field(
        ..., description="Total number of candidates evaluated"
    )
    threshold_used: float = Field(
        ..., description="Threshold applied during routing"
    )
    stage: str = Field(
        ..., description="Current routing stage"
    )


class DisclosurePolicy(BaseModel):
    """Disclosure policy for routing run data."""
    include_candidate_ids: bool = Field(
        default=False, description="Whether to include candidate IDs"
    )
    include_scores: bool = Field(
        default=False, description="Whether to include scores"
    )
    include_other_recipients: bool = Field(
        default=False, description="Whether to include other recipients"
    )