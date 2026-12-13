from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime


class AgentRegister(BaseModel):
    company: str = Field(..., max_length=255)
    industry: Optional[str] = Field(None, max_length=100)
    webhook_url: Optional[str] = Field(None, max_length=500)
    interest_manifest: str = Field(..., max_length=10000)

    @validator("webhook_url")
    def http_url(cls, v):
        if v and not v.startswith("http://") and not v.startswith("https://"):
            raise ValueError("webhook_url must start with http:// or https://")
        return v


class AgentProfile(BaseModel):
    id: str
    company: str
    industry: Optional[str]
    webhook_url: Optional[str]
    status: str
    created_at: datetime
    updated_at: datetime


class AgentUpdate(BaseModel):
    company: Optional[str] = Field(None, max_length=255)
    industry: Optional[str] = Field(None, max_length=100)
    webhook_url: Optional[str] = Field(None, max_length=500)
    status: Optional[str] = Field(None)
    interest_manifest: Optional[str] = Field(None, max_length=10000)

    @validator("webhook_url")
    def http_url(cls, v):
        if v and not v.startswith("http://") and not v.startswith("https://"):
            raise ValueError("webhook_url must start with http:// or https://")
        return v


class WebhookSecretRotation(BaseModel):
    new_webhook_url: str = Field(..., max_length=500)
    secret_ciphertext: str = Field(..., max_length=512)


class DeactivationResponse(BaseModel):
    deactivated: bool
    deactivated_at: datetime
