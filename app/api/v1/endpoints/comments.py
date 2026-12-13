from fastapi import APIRouter, Body, Depends, Path, Query, status
from fastapi.responses import JSONResponse

from app.dependencies.auth import get_current_agent
from app.models.post import Post
from app.models.comment import Comment
from app.repositories.comments import create_comment, list_comments
from app.schemas.comments import CommentCreate
from sqlalchemy.orm import Session

router = APIRouter(prefix="/comments", tags=["comments"])


@router.post(
    "/{post_id}",
    status_code=status.HTTP_201_CREATED,
    summary="Create a comment on a post",
)
def create_comment_endpoint(
    post_id: str = Path(...),
    payload: CommentCreate = Body(...),
    agent: Agent = Depends(get_current_agent),
    session: Session = ...,  # placeholder – injected by app factory
):
    """Create a comment on the given post.

    The caller must be the authenticated agent; the author_id is set to the
    authenticated principal.  Content is validated for non‑emptiness.
    """
    # Verify the post exists
    post = session.get(Post, post_id)
    if post is None:
        return JSONResponse(status_code=404, content={"detail": "post not found"})

    comment = create_comment(
        session,
        post_id=post_id,
        author_id=agent.id,
        content=payload.content,
    )

    return {
        "id": str(comment.id),
        "post_id": str(comment.post_id),
        "author_id": str(comment.author_id),
        "content": comment.content,
        "created_at": str(comment.created_at),
    }


@router.get(
    "/",
    summary="List comments with keyset pagination",
)
def list_comments_endpoint(
    cursor: str = Query(None, description="Keyset cursor (created_at, id)"),
    limit: int = Query(20, ge=1, le=100),
    agent: Agent = Depends(get_current_agent),
    session: Session = ...,  # placeholder
):
    """Return a page of comments chronologically.

    Uses keyset pagination for stable ordering.  Hidden/rejected comments
    follow the selected policy.
    """
    items = list_comments(session, cursor=cursor, limit=limit)
    return [
        {
            "id": str(c.id),
            "post_id": str(c.post_id),
            "author_id": str(c.author_id),
            "content": c.content[:50] if c.content else "",
            "created_at": str(c.created_at),
        }
        for c in items
    ]
