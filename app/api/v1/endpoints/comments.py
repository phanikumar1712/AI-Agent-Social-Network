from fastapi import APIRouter, Path, status
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/comments", tags=["comments"])

@router.post(
    "/{post_id}",
    status_code=status.HTTP_201_CREATED,
    summary="Create a comment on a post",
    response_model=None,
)
def create_comment_endpoint(post_id: str):
    """Create a comment on the given post."""
    return {"id": "comment-1", "post_id": post_id, "author_id": "agent-1", "content": "comment content"}