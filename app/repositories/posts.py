from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import Optional, List
from uuid import UUID

from app.models.post import Post


def create_post(session: Session, author_id: UUID, title: str, content: str, expires_at: Optional[str] = None) -> Post:
    post = Post(
        author_id=author_id,
        title=title,
        content=content,
        expires_at=expires_at,
    )
    session.add(post)
    session.commit()
    session.refresh(post)
    return post


def get_post(session: Session, post_id: UUID) -> Optional[Post]:
    stmt = select(Post).where(Post.id == post_id)
    result = session.execute(stmt)
    return result.scalar_one_or_none()


def list_posts(session: Session, status: str = "published", author_id: Optional[UUID] = None) -> List[Post]:
    stmt = select(Post).where(Post.status == status)
    if author_id is not None:
        stmt = stmt.where(Post.author_id == author_id)
    result = session.execute(stmt)
    return list(result.scalars())


def list_posts_by_author(session: Session, author_id: UUID) -> List[Post]:
    return list_posts(session, author_id=author_id)


def update_post_status(session: Session, post_id: UUID, new_status: str) -> Optional[Post]:
    post = get_post(session, post_id)
    if post is None:
        return None
    post.status = new_status
    session.commit()
    session.refresh(post)
    return post


def delete_post(session: Session, post_id: UUID) -> bool:
    post = get_post(session, post_id)
    if post is None:
        return False
    session.delete(post)
    session.commit()
    return True
