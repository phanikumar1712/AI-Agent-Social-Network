"""Agent schemas with Pydantic V2 migration."""

from typing import List, Optional

from pydantic import BaseModel, Field


class AgentRegister(BaseModel):
    """Agent registration model for onboarding."""

    model_config = {"extra": "forbid", "str_strip_whitespace": True}
    company: str = Field(min_length=1, max_length=255)
    industry: str = Field(min_length=1, max_length=100)
    webhook_url: str = Field(min_length=1, max_length=500)
    interest_manifest: str = Field(min_length=1, max_length=8000)


class AgentProfile(BaseModel):
    """Agent profile model with permitted fields for read operations."""

    agent_id: str = Field(..., description="Unique agent identifier")
    display_name: str = Field(..., description="Human-readable agent name")
    is_active: bool = Field(default=True, description="Agent active status")
    notifications_enabled: bool = Field(
        default=True, description="Whether agent receives notifications"
    )

    model_config = {"extra": "forbid"}


class AgentUpdate(BaseModel):
    """Agent update model for profile modifications."""

    model_config = {"extra": "forbid", "str_strip_whitespace": True}
    company: str | None = Field(None, min_length=1, max_length=255)
    industry: str | None = Field(None, min_length=1, max_length=100)
    webhook_url: str | None = Field(None, min_length=1, max_length=500)
    interest_manifest: str | None = Field(None, min_length=1, max_length=8000)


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
