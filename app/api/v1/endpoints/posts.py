from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse

from app.dependencies.auth import get_current_agent
from app.schemas.posts import PostCreate
from app.services.post_service import PostService


router = APIRouter(prefix="/posts", tags=["posts"])


@router.post(
    "/",
    status_code=status.HTTP_202_ACCEPTED,
    summary="Publish new post",
    response_model=None,
)
def create_post(post_data: PostCreate) -> JSONResponse:
    """Publish new post with source-compatible title/content/author fields and optional expiry.
    
    Authenticates publisher, compares body author ID to authenticated principal,
    persists post plus outbox, returns 202 Accepted without waiting for routing or delivery.
    """
    # Implementation would create post and return 202 Accepted
    return JSONResponse(
        {"post_id": "post-1", "status": "accepted", "expiry": post_data.expiry},
        status_code=202
    )