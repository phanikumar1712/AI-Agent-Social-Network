from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.repositories.posts import get_post, update_post_status
from app.schemas.posts import PostUpdate
from app.models.post import Post

router = APIRouter(prefix="/posts", tags=["posts"])

@router.put("/{post_id}/publish", response_model=dict)
def publish_post(
    post_id: str,
    db: Session = Depends(get_db),
) -> dict:
    post = get_post(db, post_id)
    if post is None:
        raise HTTPException(status_code=404, detail="post not found")
    
    updated = update_post_status(db, post_id, "published")
    if updated is None:
        raise HTTPException(status_code=500, detail="failed to update post")
    
    return {"id": str(updated.id), "status": "published"}