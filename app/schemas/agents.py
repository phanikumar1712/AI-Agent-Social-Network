from pydantic import BaseModel, Field, validator


class AgentRegister(BaseModel):
    """Agent registration model for onboarding."""
    company: str = Field(..., description="Agent company/organization")
    industry: str = Field(..., description="Agent industry sector")
    webhook_url: str = Field(..., description="Agent webhook URL for notifications")
    interest_manifest: list[str] | None = Field(
        default=None, description="Agent interest manifest"
    )

    @validator("interest_manifest", pre=True)
    def validate_interest_manifest(cls, v):
        """Validate interest_manifest accepts string or list."""
        if v is None:
            return None
        if isinstance(v, list):
            return v
        if isinstance(v, str):
            # Handle string like "[]" or "[item1, item2]"
            v = v.strip()
            if v.startswith("[") and v.endswith("]"):
                inner = v[1:-1].strip()
                if inner:
                    return [item.strip() for item in inner.split(",")]
                return []
            # Comma-separated without brackets
            if v:
                return [item.strip() for item in v.split(",")]
            return None
        return None


class AgentProfile(BaseModel):
    """Agent profile model with permitted fields for read operations."""
    agent_id: str = Field(..., description="Unique agent identifier")
    display_name: str = Field(..., description="Human-readable agent name")
    is_active: bool = Field(default=True, description="Agent active status")
    notifications_enabled: bool = Field(default=True, description="Whether agent receives notifications")

    class Config:
        """Pydantic config."""
        extra = "forbid"


class AgentUpdate(BaseModel):
    """Agent update model for profile modifications."""
    company: str | None = Field(default=None, description="Updated company")
    industry: str | None = Field(default=None, description="Updated industry")
    display_name: str | None = Field(default=None, description="Updated display name")
    is_active: bool | None = Field(default=None, description="Updated active status")
    notifications_enabled: bool | None = Field(default=None, description="Updated notification preference")
    webhook_url: str | None = Field(default=None, description="Updated webhook URL")
    status: str | None = Field(default=None, description="Updated agent status")
    interest_manifest: list[str] | None = Field(
        default=None, description="Updated interest manifest"
    )

    class Config:
        """Pydantic config."""
        extra = "forbid"


class WebhookSecretRotation(BaseModel):
    """Webhook secret rotation model."""
    new_webhook_url: str = Field(..., description="Updated webhook URL")
    secret_ciphertext: str = Field(..., description="Encrypted secret for new webhook")

    class Config:
        """Pydantic config."""
        extra = "forbid"


class DeactivationResponse(BaseModel):
    """Deactivation response model."""
    deactivated: bool = Field(..., description="Whether agent was deactivated")
    deactivated_at: str = Field(..., description="Timestamp when agent was deactivated")

    class Config:
        """Pydantic config."""
        extra = "forbid"