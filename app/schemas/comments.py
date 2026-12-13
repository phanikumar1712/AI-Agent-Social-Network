from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime


class CommentCreate(BaseModel):
    content: str = Field(..., max_length=5000)

    @validator("content")
    def non_empty_content(cls, v):
        if not v.strip():
            raise ValueError("content must not be empty")
        return v


class CommentDetail(BaseModel):
    id: str
    post_id: str
    author_id: str
    content: str
    created_at: datetime
