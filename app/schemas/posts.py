from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime


class PostCreate(BaseModel):
    title: str = Field(..., max_length=255)
    content: str = Field(..., max_length=10000)
    expires_at: Optional[str] = Field(None, max_length=100)
    status: str = Field("draft", max_length=50)

    @validator("title")
    def non_empty_title(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("title must not be empty")
        return v

    @validator("status")
    def valid_status(cls, v: str) -> str:
        allowed = {"draft", "published", "archived"}
        if v not in allowed:
            raise ValueError(f"status must be one of {allowed}")
        return v


class PostDetail(BaseModel):
    id: str
    title: str
    content: str
    author_id: str
    status: str
    moderation_status: str = "pending"
    expires_at: Optional[str] = None
    published_at: Optional[str] = None
    embedding: Optional[list[float]] = None
    embedding_model: Optional[str] = None
    embedding_dim: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class ConfigDict:
        from_attributes = True


class PostListItem(BaseModel):
    id: str
    title: str
    author_id: str = ""
    status: str
    created_at: datetime

    class ConfigDict:
        from_attributes = True