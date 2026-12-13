from pydantic import BaseModel, Field


class InternalEvent(BaseModel):
    """Versioned internal event envelope."""
    event_id: str = Field(..., description="Unique event identifier")
    event_type: str = Field(..., description="Event type name")
    occurred_at: str = Field(..., description="Timestamp when event occurred")
    aggregate_type: str = Field(..., description="Type of aggregate that generated event")
    aggregate_id: str = Field(..., description="ID of aggregate that generated event")
    schema_version: str = Field(
        default="1.0", description="Schema version for compatibility"
    )
    payload: dict = Field(
        default_factory=dict, description="Event payload data"
    )
    
    class Config:
        """Pydantic config."""
        extra = "forbid"


class OutboundEvent(BaseModel):
    """Outbound event model for publishing."""
    event_id: str = Field(..., description="Unique event identifier")
    event_type: str = Field(..., description="Event type name")
    occurred_at: str = Field(..., description="Timestamp when event occurred")
    post_id: str = Field(..., description="Post ID associated with event")
    publisher_id: str = Field(..., description="Publisher agent ID")
    
    class Config:
        """Pydantic config."""
        extra = "forbid"


class WebhookEvent(BaseModel):
    """Webhook event model for canonical payload."""
    event_id: str = Field(..., description="Unique event identifier")
    event_type: str = Field(..., description="Event type name")
    occurred_at: str = Field(..., description="Timestamp when event occurred")
    post_id: str = Field(..., description="Post ID associated with event")
    payload: dict = Field(
        default_factory=dict, description="Canonical webhook payload"
    )
    
    class Config:
        """Pydantic config."""
        extra = "forbid"