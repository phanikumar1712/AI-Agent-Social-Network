from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime


class PostCreate(BaseModel):
    title: str = Field(..., max_length=255)
    content: str = Field(...)
    expires_at: Optional[datetime] = Field(None)

    @validator("title")
    def non_empty_title(cls, v):
        if not v.strip():
            raise ValueError("title must not be empty")
        return v


class PostDetail(BaseModel):
    id: str
    title: str
    content: str
    status: str
    author_id: str
    created_at: datetime
    updated_at: datetime
    expires_at: Optional[datetime] = None


class PostListItem(BaseModel):
    id: str
    title: str
    status: str
    created_at: datetime
