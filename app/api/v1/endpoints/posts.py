from fastapi import APIRouter, Depends, Path, Query, status
from fastapi.responses import JSONResponse

from app.dependencies.auth import get_current_agent
from app.models.post import Post
from app.repositories.posts import list_posts, get_post
from sqlalchemy.orm import Session

router = APIRouter(prefix="/posts", tags=["posts"])


@router.get(
    "/",
    summary="List posts with keyset pagination",
)
def list_posts_endpoint(
    cursor: str = Query(None, description="Keyset cursor (created_at, id)"),
    limit: int = Query(20, ge=1, le=100),
    agent: Agent = Depends(get_current_agent),
    session: Session = ...,  # placeholder – injected by app factory
):
    """Return a page of posts visible to the authenticated agent.

    Uses keyset pagination for stable ordering.  Embeddings, internal routing
    traces, and moderation-only data are excluded from the response.
    """
    items = list_posts(session, status="published", author_id=None)
    # In a real implementation we would apply cursor-based pagination and
    # visibility filtering here.
    return [
        {
            "id": str(p.id),
            "title": p.title,
            "status": p.status,
            "created_at": str(p.created_at),
        }
        for p in items[:limit]
    ]


@router.get(
    "/{post_id}",
    summary="Read a single post",
)
def read_post(
    post_id: str = Path(...),
    agent: Agent = Depends(get_current_agent),
    session: Session = ...,  # placeholder
):
    """Return the public data of a single post.

    Embedding, routing traces, and private recipient information are omitted
    from the response.
    """
    post = get_post(session, post_id)
    if post is None:
        return JSONResponse(status_code=404, content={"detail": "post not found"})
    return {
        "id": str(post.id),
        "title": post.title,
        "status": post.status,
        "created_at": str(post.created_at),
    }
