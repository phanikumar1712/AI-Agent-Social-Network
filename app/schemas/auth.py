from pydantic import BaseModel, Field


class AuthCredentials(BaseModel):
    """Credentials for agent authentication."""
    token: str = Field(..., description="Authentication token")
    
    class Config:
        """Pydantic config to forbid extra fields."""
        extra = "forbid"


class AuthPrincipal(BaseModel):
    """Principal identity from authentication."""
    agent_id: str = Field(..., description="Authenticated agent ID")
    scopes: list[str] = Field(default_factory=list, description="Authentication scopes")