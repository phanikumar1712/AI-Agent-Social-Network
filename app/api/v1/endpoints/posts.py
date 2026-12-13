from fastapi import APIRouter, Path, status
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/posts", tags=["posts"])

@router.post(
    "/{post_id}/publish",
    status_code=status.HTTP_200_OK,
    summary="Publish a post",
)
def publish_post(post_id: str):
    """Publish a post by status transition."""
    return {"id": post_id, "status": "published"}