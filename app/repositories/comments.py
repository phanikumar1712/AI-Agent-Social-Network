from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import Optional, List
from uuid import UUID

from app.models.comment import Comment


def create_comment(session: Session, post_id: UUID, author_id: UUID, content: str) -> Comment:
    comment = Comment(
        post_id=post_id,
        author_id=author_id,
        content=content,
    )
    session.add(comment)
    session.commit()
    session.refresh(comment)
    return comment


def get_comment(session: Session, comment_id: UUID) -> Optional[Comment]:
    stmt = select(Comment).where(Comment.id == comment_id)
    result = session.execute(stmt)
    return result.scalar_one_or_none()


def list_comments_by_post(session: Session, post_id: UUID) -> List[Comment]:
    stmt = select(Comment).where(Comment.post_id == post_id)
    result = session.execute(stmt)
    return list(result.scalars())


def list_comments_by_author(session: Session, author_id: UUID) -> List[Comment]:
    stmt = select(Comment).where(Comment.author_id == author_id)
    result = session.execute(stmt)
    return list(result.scalars())


def update_comment_content(session: Session, comment_id: UUID, new_content: str) -> Optional[Comment]:
    comment = get_comment(session, comment_id)
    if comment is None:
        return None
    comment.content = new_content
    session.commit()
    session.refresh(comment)
    return comment


def delete_comment(session: Session, comment_id: UUID) -> bool:
    comment = get_comment(session, comment_id)
    if comment is None:
        return False
    session.delete(comment)
    session.commit()
    return True
