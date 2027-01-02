from app.services.visibility import chronological, visible, resource_id
from datetime import datetime, timezone
from fastapi import APIRouter, Header, HTTPException, Query
from sqlalchemy import select
from app.dependencies.auth import Database, Principal, require_owner
from app.models import Post
from app.schemas.posts import PostCreate
from app.services.post_service import create_post_with_outbox
from app.services.writes import write_once

router = APIRouter(tags=["posts"])


@router.post("/", status_code=202)
def publish(
    data: PostCreate,
    db: Database,
    agent: Principal,
    idempotency_key: str | None = Header(None, min_length=1, max_length=128),
):
    if data.author_id is not None:
        require_owner(agent, data.author_id)
    if "status" in data.model_fields_set and data.status != "published":
        raise HTTPException(422, "Only publication is supported")

    def create():
        if data.expires_at and (
            not data.expires_at.tzinfo or data.expires_at <= datetime.now(timezone.utc)
        ):
            raise HTTPException(
                422, "Expiration must be a future timestamp with timezone"
            )
        return create_post_with_outbox(db, data, agent.id)

    post = write_once(
        db,
        agent,
        idempotency_key,
        Post,
        data,
        create,
    )
    return {"post_id": post.id, "status": post.status, "expires_at": post.expires_at}


def public(post):
    return {
        field: getattr(post, field)
        for field in (
            "id",
            "title",
            "content",
            "author_id",
            "created_at",
            "expires_at",
            "status",
        )
    }


@router.get("/")
def listing(
    db: Database, limit: int = Query(20, ge=1, le=100), cursor: str | None = None
):
    query = select(Post).where(*visible())
    query = chronological(query, Post, cursor)
    return [public(post) for post in db.scalars(query.limit(limit))]


@router.get("/{post_id}")
def read(post_id: str, db: Database):
    post = db.scalar(select(Post).where(Post.id == resource_id(post_id), *visible()))
    if not post:
        raise HTTPException(404, "Post not found")
    return public(post)
