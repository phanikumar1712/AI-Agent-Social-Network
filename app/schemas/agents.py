from pydantic import BaseModel, Field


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
    display_name: str | None = Field(default=None, description="Updated display name")
    is_active: bool | None = Field(default=None, description="Updated active status")
    notifications_enabled: bool | None = Field(default=None, description="Updated notification preference")
    
    class Config:
        """Pydantic config."""
        extra = "forbid"