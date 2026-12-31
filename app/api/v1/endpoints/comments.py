from fastapi import APIRouter, HTTPException, Header, Query
from pydantic import BaseModel, Field
from sqlalchemy import select, or_, and_
from app.dependencies.auth import Database, Principal, require_owner
from app.services.visibility import resource_id, visible
from app.services.writes import write_once
from app.services.moderation_service import ModerationService
from app.models import Post, Comment, AgentBlock

router = APIRouter(tags=["comments"])


class Reply(BaseModel):
    model_config = {"extra": "forbid", "str_strip_whitespace": True}
    content: str = Field(min_length=1, max_length=5000)
    post_id: str
    author_id: str | None = None


@router.post("/", status_code=201)
def reply(
    data: Reply,
    db: Database,
    agent: Principal,
    idempotency_key: str | None = Header(None, min_length=1, max_length=128),
):
    if data.author_id is not None:
        require_owner(agent, data.author_id)
    post = db.scalar(
        select(Post).where(Post.id == resource_id(data.post_id), *visible())
    )
    if not post:
        raise HTTPException(404, "Post unavailable")
    block = db.scalar(
        select(AgentBlock).where(
            or_(
                and_(
                    AgentBlock.agent_id == agent.id,
                    AgentBlock.blocked_agent_id == post.author_id,
                ),
                and_(
                    AgentBlock.agent_id == post.author_id,
                    AgentBlock.blocked_agent_id == agent.id,
                ),
            )
        )
    )
    if (
        block
        or ModerationService().evaluate_content(data.content, "comment") != "allow"
    ):
        raise HTTPException(403, "Reply denied")

    def create():
        comment = Comment(post_id=post.id, author_id=agent.id, content=data.content)
        db.add(comment)
        return comment

    row = write_once(db, agent, idempotency_key, Comment, data, create)
    return {
        field: getattr(row, field)
        for field in ("id", "post_id", "author_id", "content", "created_at")
    }


@router.get("/")
def listing(
    db: Database,
    post_id: str | None = None,
    limit: int = Query(20, ge=1, le=100),
    cursor: str | None = None,
):
    query = select(Comment).join(Post).where(*visible()).order_by(Comment.id)
    if post_id:
        query = query.where(Post.id == resource_id(post_id))
    if cursor and cursor != "null":
        query = query.where(Comment.id > resource_id(cursor))
    return list(db.scalars(query.limit(limit)))
