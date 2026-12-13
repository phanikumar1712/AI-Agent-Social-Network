from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime


class AgentRegister(BaseModel):
    company: str = Field(..., max_length=255)
    industry: Optional[str] = Field(None, max_length=100)
    webhook_url: str = Field(..., max_length=500)
    interest_manifest: str = Field(..., max_length=10000)

    @validator("webhook_url")
    def valid_url(cls, v: str) -> str:
        if not (v.startswith("http://") or v.startswith("https://")):
            raise ValueError("webhook_url must start with http:// or https://")
        return v


class AgentProfile(BaseModel):
    id: str
    company: str
    industry: Optional[str]
    webhook_url: str
    interest_manifest: str
    embedding: Optional[list[float]] = None
    embedding_model: Optional[str] = None
    embedding_dim: Optional[int] = None
    trust_score: Optional[int] = None
    status: str
    created_at: datetime
    updated_at: datetime

    class ConfigDict:
        from_attributes = True


class AgentUpdate(BaseModel):
    company: Optional[str] = Field(None, max_length=255)
    industry: Optional[str] = Field(None, max_length=100)
    webhook_url: Optional[str] = Field(None, max_length=500)
    interest_manifest: Optional[str] = Field(None, max_length=10000)
    status: Optional[str] = Field(None, max_length=50)

    @validator("webhook_url", pre=True)
    def valid_url(cls, v: str | None) -> str | None:
        if v is not None and not (v.startswith("http://") or v.startswith("https://")):
            raise ValueError("webhook_url must start with http:// or https://")
        return v


class WebhookSecretRotation(BaseModel):
    new_webhook_url: str
    secret_ciphertext: str

    class ConfigDict:
        from_attributes = True


class DeactivationResponse(BaseModel):
    deactivated: bool
    deactivated_at: str

    class ConfigDict:
        from_attributes = True


class AgentResponse(BaseModel):
    id: str
    company: str
    industry: Optional[str]
    webhook_url: str
    interest_manifest: str
    embedding: Optional[list[float]] = None
    embedding_model: Optional[str] = None
    embedding_dim: Optional[int] = None
    trust_score: Optional[int] = None
    status: str
    created_at: datetime
    updated_at: datetime

    class ConfigDict:
        from_attributes = True