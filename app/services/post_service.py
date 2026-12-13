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
from app.services.embedding_service import EmbeddingService
from app.integrations.embedding_provider import EmbeddingProvider
from app.core.config import settings


_embedding_service: Optional[EmbeddingService] = None


def _get_embedding_service() -> EmbeddingService:
    global _embedding_service
    if _embedding_service is None:
        from app.integrations.huggingface_provider import HuggingFaceProvider

        _embedding_service = EmbeddingService(
            HuggingFaceProvider(
                model=settings.EMBEDDING_MODEL,
                api_key=settings.EMBEDDING_API_KEY,
            )
        )
    return _embedding_service


def _moderation_gate(content: str) -> str:
    """Simple moderation check – in production this would call a dedicated service.

    Returns ``"approved"`` if the content passes, otherwise ``"blocked"``.
    """
    forbidden = ["spam", "scam", "illegal"]
    lowered = content.lower()
    if any(word in lowered for word in forbidden):
        return "blocked"
    return "approved"


def create_post_with_outbox(session: Session, payload: PostCreate, author_id: UUID) -> Post:
    """Create a post and its durable outbox event in one logical step.

    The post is persisted first; then an outbox event is queued. If anything
    fails the caller can roll back the entire transaction.

    Additionally, a vector embedding is generated from the post title/content
    and stored with model metadata so that downstream routing can use semantic
    search.

    A moderation gate is run before the post is considered published; blocked
    posts are not routed and do not emit the ``post.published`` event.
    """

    # 1. persist the post
    post = create_post(
        session,
        author_id=author_id,
        title=payload.title,
        content=payload.content,
        expires_at=payload.expires_at,
    )

    # 2. run moderation gate
    moderation_status = _moderation_gate(payload.content)
    post.moderation_status = moderation_status

    # 3. generate embedding from title + content (only if moderation passed)
    emb_svc = _get_embedding_service()
    if moderation_status == "approved":
        try:
            combined = f"{payload.title} {payload.content}"
            vector, prov, model, dim = emb_svc.embed(combined)
        except Exception:
            vector = []
            prov = "none"
            model = settings.EMBEDDING_MODEL
            dim = settings.EMBEDDING_DIMENSION
    else:
        vector = []
        prov = "none"
        model = settings.EMBEDDING_MODEL
        dim = settings.EMBEDDING_DIMENSION

    # 4. persist embedding, model, and dimension
    from app.repositories.posts import update_post_embedding as _update_emb

    _update_emb(
        session,
        post_id=str(post.id),
        embedding=vector,
        embedding_model=model,
        embedding_dim=dim,
        embedding_service=emb_svc,
    )

    # 5. queue an outbox event for downstream workers
    # Only publish events for approved posts; blocked posts get a different type
    event_type = "post.created" if moderation_status == "approved" else "post.moderation_blocked"
    create_outbox_event(
        session,
        aggregate_id=post.id,
        event_type=event_type,
        payload={
            "title": post.title,
            "author_id": str(author_id),
            "moderation_status": moderation_status,
        },
    )

    # 6. refresh and return
    session.refresh(post)
    return post


def get_post_by_id(session: Session, post_id: UUID) -> Optional[Post]:
    return get_post(session, post_id)
