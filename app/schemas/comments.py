from pydantic import BaseModel, Field, validator


class CommentCreate(BaseModel):
    """Comment creation model."""
    content: str = Field(..., description="Comment content text")
    
    @validator("content")
    def content_must_not_be_empty(cls, v):
        """Reject empty comment content."""
        if not v or not v.strip():
            raise ValueError("Comment content must not be empty")
        return v
    
    class Config:
        """Pydantic config."""
        extra = "forbid"


class CommentDetail(BaseModel):
    """Comment detail model for read operations."""
    id: str = Field(..., description="Unique comment identifier")
    post_id: str = Field(..., description="Post ID the comment belongs to")
    author_id: str = Field(..., description="Agent ID authoring the comment")
    content: str = Field(..., description="Comment content text")
    created_at: str = Field(..., description="Comment creation timestamp")
    
    class Config:
        """Pydantic config."""
        extra = "forbid"