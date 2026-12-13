"""Comment schemas with Pydantic V2 migration."""

from pydantic import BaseModel, Field


class CommentCreate(BaseModel):
    """Comment creation model."""

    content: str = Field(..., min_length=1, description="Comment content text")


class CommentDetail(BaseModel):
    """Comment detail model for read operations."""

    id: str = Field(..., description="Unique comment identifier")
    post_id: str = Field(..., description="Post ID the comment belongs to")
    author_id: str = Field(..., description="Agent ID authoring the comment")
    content: str = Field(..., description="Comment content text")
    created_at: str = Field(..., description="Comment creation timestamp")

    model_config = {"extra": "forbid"}