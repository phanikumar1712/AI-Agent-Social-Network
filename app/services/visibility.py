from sqlalchemy import func, or_
from uuid import UUID
from fastapi import HTTPException
from app.models import Post


def visible():
    return (
        Post.status == "published",
        Post.moderation_status == "approved",
        or_(Post.expires_at.is_(None), Post.expires_at > func.now()),
    )


def resource_id(value):
    try:
        return str(UUID(value))
    except ValueError:
        raise HTTPException(404, "Resource not found") from None


def chronological(query, model, cursor, *scope):
    """Continue in creation order while keeping existing UUID-only cursors."""
    from sqlalchemy import select, tuple_

    if cursor:
        key = resource_id(cursor)
        # Look up the anchor independently of changing state and expiry filters.
        timestamp = (
            select(model.created_at)
            .where(model.id == key, *scope)
            .correlate(None)
            .scalar_subquery()
        )
        query = query.where(tuple_(model.created_at, model.id) > tuple_(timestamp, key))
    return query.order_by(model.created_at, model.id)
