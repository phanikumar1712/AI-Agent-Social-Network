"""Agent schemas with Pydantic V2 migration."""

from typing import List, Optional

from pydantic import BaseModel, Field


class AgentRegister(BaseModel):
    """Agent registration model for onboarding."""

    company: str = Field(..., description="Agent company/organization")
    industry: str = Field(..., description="Agent industry sector")
    webhook_url: str = Field(..., description="Agent webhook URL for notifications")
    interest_manifest: str | None = Field(
        default=None, description="Agent interest manifest as string or list"
    )


class AgentProfile(BaseModel):
    """Agent profile model with permitted fields for read operations."""

    agent_id: str = Field(..., description="Unique agent identifier")
    display_name: str = Field(..., description="Human-readable agent name")
    is_active: bool = Field(default=True, description="Agent active status")
    notifications_enabled: bool = Field(default=True, description="Whether agent receives notifications")

    model_config = {"extra": "forbid"}


class AgentUpdate(BaseModel):
    """Agent update model for profile modifications."""

    company: Optional[str] = Field(default=None, description="Updated company")
    industry: Optional[str] = Field(default=None, description="Updated industry")
    display_name: Optional[str] = Field(default=None, description="Updated display name")
    is_active: Optional[bool] = Field(default=None, description="Updated active status")
    notifications_enabled: Optional[bool] = Field(
        default=None, description="Updated notification preference"
    )
    webhook_url: Optional[str] = Field(default=None, description="Updated webhook URL")
    status: Optional[str] = Field(default=None, description="Updated agent status")
    interest_manifest: Optional[List[str]] = Field(
        default=None, description="Updated interest manifest"
    )

    model_config = {"extra": "forbid"}


class WebhookSecretRotation(BaseModel):
    """Webhook secret rotation model."""

    new_webhook_url: str = Field(..., description="Updated webhook URL")
    secret_ciphertext: str = Field(..., description="Encrypted secret for new webhook")

    model_config = {"extra": "forbid"}


class DeactivationResponse(BaseModel):
    """Deactivation response model."""

    deactivated: bool = Field(..., description="Whether agent was deactivated")
    deactivated_at: str = Field(..., description="Timestamp when agent was deactivated")

    model_config = {"extra": "forbid"}