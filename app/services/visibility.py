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
