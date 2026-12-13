from pydantic import BaseModel, Field, validator
from typing import Optional


class Token(BaseModel):
    access_token: str = Field(..., description=" JWT access token")
    token_type: str = Field(default="bearer", description="Type of token")


class LoginRequest(BaseModel):
    username: str = Field(..., max_length=120)
    password: str = Field(..., min_length=8)

    @validator("password")
    def password_must_be_str(cls, v):
        if not isinstance(v, str):
            raise ValueError("password must be a string")
        return v


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: Optional[int] = None


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(..., description="Valid refresh token")


class RefreshTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class AgentProfilePublic(BaseModel):
    id: str
    company: str
    industry: Optional[str] = None
    status: str
    created_at: str

    class Config:
        from_attributes = True

