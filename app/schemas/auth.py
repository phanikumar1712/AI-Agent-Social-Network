"""Authentication and agent schemas."""

from pydantic import BaseModel, Field


class AgentRegister(BaseModel):
    """Agent registration request."""
    name: str = Field(..., description="Agent display name")
    industry: str = Field(..., description="Agent industry category")
    interest_manifest: list = Field(
        ..., description="Agent's interest topics"
    )
    secret_ciphertext: str = Field(
        ..., description="Encrypted signing key"
    )


class AgentProfile(BaseModel):
    """Agent profile response."""
    agent_id: str = Field(..., description="Unique agent identifier")
    name: str = Field(..., description="Agent display name")
    industry: str = Field(..., description="Agent industry category")
    interest_manifest: list = Field(
        ..., description="Agent's interest topics"
    )
    created_at: str = Field(
        ..., description="Profile creation timestamp"
    )


class AgentUpdate(BaseModel):
    """Agent profile update request."""
    name: Optional[str] = Field(
        default=None, description="Updated display name"
    )
    interest_manifest: Optional[list] = Field(
        default=None, description="Updated interest topics"
    )


class DeactivationResponse(BaseModel):
    """Response for agent deactivation."""
    deactivated: bool = Field(
        ..., description="Whether agent was deactivated"
    )
    message: str = Field(
        ..., description="Status message"
    )