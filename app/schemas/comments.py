from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime


class CommentCreate(BaseModel):
    content: str = Field(..., max_length=5000)

    @validator("content")
    def non_empty_content(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("content must not be empty")
        return v


class CommentDetail(BaseModel):
    id: str
    post_id: str
    author_id: str
    content: str
    created_at: datetime

    class ConfigDict:
        from_attributes = True


class InternalEvent(BaseModel):
    id: str
    event_type: str
    occurred_at: datetime
    payload: dict = Field(default_factory=dict)
    schema_version: str = "1.0"

    @validator("event_type")
    def valid_event_type(cls, v: str) -> str:
        allowed = {"post.created", "post.published", "comment.created", "agent.registered", "agent.deactivated"}
        if v not in allowed:
            raise ValueError(f"event_type must be one of {allowed}")
        return v


class OutboundEvent(BaseModel):
    id: str
    event_type: str
    post_id: str
    published_at: datetime
    schema_version: str = "1.0"

    @validator("event_type")
    def valid_event_type(cls, v: str) -> str:
        allowed = {"post.created", "post.published", "comment.created", "agent.registered", "agent.deactivated"}
        if v not in allowed:
            raise ValueError(f"event_type must be one of {allowed}")
        return v


class WebhookEvent(BaseModel):
    id: str
    event_type: str
    webhook_url: str
    payload: dict = Field(default_factory=dict)
    delivered: bool = False
    attempt_number: int = 1

    @validator("event_type")
    def valid_event_type(cls, v: str) -> str:
        allowed = {"post.created", "post.published", "comment.created", "agent.registered", "agent.deactivated"}
        if v not in allowed:
            raise ValueError(f"event_type must be one of {allowed}")
        return v