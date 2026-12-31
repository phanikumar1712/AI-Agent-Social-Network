"""Post schemas with Pydantic V2 migration."""

from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


class PostCreate(BaseModel):
    """Post creation model."""

    title: str = Field(..., max_length=255)
    content: str = Field(..., min_length=1, max_length=10000)
    expires_at: datetime | None = None
    author_id: str | None = None
    model_config = {"extra": "forbid", "str_strip_whitespace": True}
    status: str = Field("draft", max_length=50)

    @field_validator("title")
    @classmethod
    def non_empty_title(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("title must not be empty")
        return v

    @field_validator("status")
    @classmethod
    def valid_status(cls, v: str) -> str:
        allowed = {"draft", "published", "archived"}
        if v not in allowed:
            raise ValueError(f"status must be one of {allowed}")
        return v


class PostDetail(BaseModel):
    """Post detail model for read operations."""

    id: str
    title: str
    content: str
    author_id: str
    status: str = "pending"
    moderation_status: str = "pending"
    expires_at: Optional[str] = None
    published_at: Optional[str] = None
    embedding: Optional[list[float]] = None
    embedding_model: Optional[str] = None
    embedding_dim: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PostListItem(BaseModel):
    """Post list item model."""

    id: str
    title: str
    author_id: str = ""
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}
