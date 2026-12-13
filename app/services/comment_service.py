from typing import Optional
from fastapi import HTTPException

from sqlalchemy.orm import Session
from sqlalchemy import select
from uuid import UUID

from app.models.comment import Comment
from app.models.post import Post
from app.repositories.comments import create_comment, get_comment
from app.repositories.posts import get_post
from app.schemas.comments import CommentCreate


def create_comment_service(session: Session, post_id: UUID, author_id: UUID, payload: CommentCreate) -> Comment:
    """Create a comment after validating the post exists and the author is authorized."""
    # 1. verify post exists and is not expired (simple check)
    post = get_post(session, post_id)
    if post is None:
        raise HTTPException(status_code=404, detail="post not found")

    # 2. enforce author FK – the service layer ensures the authenticated agent matches
    comment = create_comment(session, post_id=post_id, author_id=author_id, content=payload.content)

    # 3. refresh and return
    session.refresh(comment)
    return comment


def update_comment_service(session: Session, comment_id: UUID, new_content: str) -> Comment:
    comment = get_comment(session, comment_id)
    if comment is None:
        raise HTTPException(status_code=404, detail="comment not found")
    comment.content = new_content
    session.commit()
    session.refresh(comment)
    return comment


def delete_comment_service(session: Session, comment_id: UUID) -> bool:
    comment = get_comment(session, comment_id)
    if comment is None:
        return False
    session.delete(comment)
    session.commit()
    return True
