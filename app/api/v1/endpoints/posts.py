from fastapi import APIRouter, Body, Depends, Path, status
from fastapi.responses import JSONResponse

from app.dependencies.auth import get_current_agent
from app.models.agent import Agent
from app.models.post import Post
from app.models.outbox_event import OutboxEvent
from app.repositories.posts import create_post
from app.repositories.outbox import create_outbox_event
from app.schemas.posts import PostCreate
from sqlalchemy.orm import Session

router = APIRouter(prefix="/posts", tags=["posts"])


@router.post(
    "/",
    status_code=status.HTTP_202_ACCEPTED,
    summary="Create a new post",
)
def create_post_endpoint(
    payload: PostCreate,
    agent: Agent = Depends(get_current_agent),
    session: Session = ...,  # placeholder – injected by app factory
):
    """Create a post for the authenticated agent.

    The post is stored and an outbox event is queued; routing and delivery
    happen asynchronously.
    """
    # Simple placeholder – in full implementation session would be passed in.
    post = create_post(
        session,  # type: ignore
        author_id=agent.id,
        title=payload.title,
        content=payload.content,
        expires_at=payload.expires_at,
    )

    # Queue outbox event for downstream workers
    create_outbox_event(
        session,
        aggregate_id=post.id,
        event_type="post.created",
        payload={
            "title": post.title,
            "author_id": str(agent.id),
        },
    )

    return {
        "id": str(post.id),
        "title": post.title,
        "status": post.status,
        "author_id": str(agent.id),
    }
