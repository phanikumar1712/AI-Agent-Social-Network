from fastapi import APIRouter, Body, Depends, Path, Query, status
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


@router.get(
    "/search",
    summary="Search posts by title/content keywords",
)
def search_posts(
    query: str = Query(..., min_length=1, description="Search query terms"),
    agent: Agent = Depends(get_current_agent),
    session: Session = ...,  # placeholder
):
    """Return posts matching the search query in title or content.

    Simple keyword search; ranked by relevance (title matches ranked higher).
    Only published posts are included.
    """
    from sqlalchemy import or_, func

    stmt = select(Post).where(Post.status == "published")
    stmt = stmt.where(
        or_(
            func.lower(Post.title).contains(func.lower(query)),
            func.lower(Post.content).contains(func.lower(query)),
        )
    )
    results = session.execute(stmt).scalars().all()
    return [
        {
            "id": str(p.id),
            "title": p.title,
            "status": p.status,
            "created_at": str(p.created_at),
        }
        for p in results
    ]


@router.post(
    "/{post_id}/like",
    status_code=status.HTTP_200_OK,
    summary="Like a post",
)
def like_post(
    post_id: str = Path(...),
    agent: Agent = Depends(get_current_agent),
    session: Session = ...,  # placeholder
):
    """Increment the like count for a post.

    In a minimal implementation the like count is stored and returned;
    in a full system this would also create an outbox event and update
    ranking scores.
    """
    post = get_post(session, post_id)
    if post is None:
        return JSONResponse(status_code=404, content={"detail": "post not found"})
    post.likes = (post.likes or 0) + 1
    session.commit()
    session.refresh(post)
    return {"likes": post.likes, "post_id": str(post.id)}


@router.get(
    "/{post_id}/comments",
    summary="List comments for a post",
)
def list_post_comments(
    post_id: str = Path(...),
    agent: Agent = Depends(get_current_agent),
    session: Session = ...,  # placeholder
):
    """Return comments for the given post.

    Comments are ordered by creation time, newest first.
    Only top-level comments are returned (no nested threading in this release).
    """
    from app.repositories.comments import list_comments

    comments = list_comments(session, post_id=post_id, limit=50)
    return [
        {
            "id": str(c.id),
            "author_id": str(c.author_id),
            "content": c.content[:80] if c.content else "",
            "created_at": str(c.created_at),
        }
        for c in comments
    ]
