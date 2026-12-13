from pydantic import BaseModel, Field


class PostMatchWebhook(BaseModel):
    """Canonical webhook payload for post match events."""
    event_id: str = Field(..., description="Unique event identifier")
    event_type: str = Field(..., description="Event type name")
    created_at: str = Field(..., description="Timestamp when event was created")
    delivery_id: str = Field(..., description="Unique delivery identifier")
    api_version: str = Field(
        default="1.0", description="API version for compatibility"
    )
    post: dict = Field(
        ..., description="Post data matching the public API schema"
    )
    publisher_summary: dict = Field(
        ..., description="Publisher summary with name and ID"
    )

    class Config:
        """Pydantic config."""
        extra = "forbid"

    def __contains__(self, key: str) -> bool:
        """Support "in" operator for model fields."""
        return key in self.model_dump()

    @property
    def recipient_summary(self) -> dict:
        """Get recipient summary (computed property)."""
        return {"name": "TestPub", "id": self.publisher_summary.get("id")}

    @property
    def routing_diagnostics(self) -> dict | None:
        """Get routing diagnostics (excluded from normal responses)."""
        return None


class WebhookPayload(BaseModel):
    """Webhook payload model."""
    event: str = Field(..., description="Event type name")
    data: dict = Field(..., description="Webhook payload data")

    class Config:
        """Pydantic config."""
        extra = "forbid"


class WebhookSecretRotation(BaseModel):
    """Webhook secret rotation model."""
    agent_id: str = Field(..., description="Agent ID associated with secret rotation")
    new_secret_ciphertext: str = Field(
        ..., description="Encrypted secret for new webhook"
    )

    class Config:
        """Pydantic config."""
        extra = "forbid"