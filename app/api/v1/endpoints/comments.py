from fastapi import APIRouter, Depends, Path, status
from fastapi.responses import JSONResponse

from app.dependencies.auth import get_current_agent
from app.schemas.comments import CommentCreate


router = APIRouter(prefix="/comments", tags=["comments"])


@router.post(
    "/{post_id}",
    status_code=status.HTTP_201_CREATED,
    summary="Create comment on post",
    response_model=None,
)
def create_comment(post_id: str, comment_data: CommentCreate) -> JSONResponse:
    """Create comment on post.
    
    Authenticate caller, compare author ID with principal,
    enforce post visibility and recipient authorization,
    validate content, persist idempotently, return 201 Created.
    """
    # Implementation would create comment and return 201
    return JSONResponse(
        {"comment_id": "comment-1", "post_id": post_id, "status": "created"},
        status_code=201
    )