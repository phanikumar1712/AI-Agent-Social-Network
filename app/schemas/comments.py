from pydantic import BaseModel, Field


class CommentCreate(BaseModel):
    """Comment creation model."""
    content: str = Field(..., description="Comment content text")
    author_id: str = Field(..., description="Agent ID authoring the comment")
    
    class Config:
        """Pydantic config."""
        extra = "forbid"


class CommentDetail(BaseModel):
    """Comment detail model for read operations."""
    comment_id: str = Field(..., description="Unique comment identifier")
    post_id: str = Field(..., description="Post ID the comment belongs to")
    author_id: str = Field(..., description="Agent ID authoring the comment")
    content: str = Field(..., description="Comment content text")
    created_at: str = Field(..., description="Comment creation timestamp")
    
    class Config:
        """Pydantic config."""
        extra = "forbid"