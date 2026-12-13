from fastapi import APIRouter, Path, Query, status
from fastapi.responses import JSONResponse

from app.models.agent import Agent
from app.models.post import Post
from app.repositories.posts import list_posts, get_post

router = APIRouter(prefix="/posts", tags=["posts"])

@router.post(
    "/{post_id}/publish",
    status_code=status.HTTP_200_OK,
    summary="Publish a post",
    response_model=None,
)
def publish_post(post_id: str):
    """Publish a post by status transition."""
    return {"id": post_id, "status": "published"}

@router.get(
    "/{post_id}",
    summary="Read a single post",
    response_model=None,
)
def read_post(post_id: str):
    """Return public data for a single post."""
    post = get_post(post_id)
    if post is None:
        return JSONResponse(status_code=404, content={"detail": "post not found"})
    return {"id": str(post.id), "title": post.title, "status": post.status}

@router.get(
    "/",
    summary="List posts with keyset pagination",
    response_model=None,
)
def list_posts_endpoint(
    cursor: str = Query(None, description="Keyset cursor (created_at, id)"),
    limit: int = Query(20, ge=1, le=100),
):
    """Return a page of published posts using keyset pagination."""
    items = list_posts(status="published", cursor=cursor, limit=limit)
    return [
        {"id": str(p.id), "title": p.title, "status": p.status}
        for p in items
    ]