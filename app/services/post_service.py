from typing import Optional
from fastapi import HTTPException

from sqlalchemy.orm import Session
from sqlalchemy import select
from uuid import UUID

from app.models.post import Post
from app.models.outbox_event import OutboxEvent
from app.repositories.posts import create_post, get_post
from app.repositories.outbox import create_outbox_event
from app.schemas.posts import PostCreate


def create_post_with_outbox(session: Session, payload: PostCreate, author_id: UUID) -> Post:
    """Create a post and its durable outbox event in one logical step.

    The post is persisted first; then an outbox event is queued. If anything
    fails the caller can roll back the entire transaction.
    """
    # 1. persist the post
    post = create_post(session, author_id=author_id, title=payload.title, content=payload.content, expires_at=payload.expires_at)

    # 2. queue an outbox event for downstream workers
    create_outbox_event(
        session,
        aggregate_id=post.id,
        event_type="post.created",
        payload={
            "title": post.title,
            "author_id": str(author_id),
        },
    )

    # 3. refresh and return
    session.refresh(post)
    return post


def get_post_by_id(session: Session, post_id: UUID) -> Optional[Post]:
    return get_post(session, post_id)
