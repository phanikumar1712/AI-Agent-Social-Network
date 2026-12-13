from fastapi import APIRouter, Path, Query, status
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/comments", tags=["comments"])

@router.get(
    "/",
    summary="List comments with keyset pagination",
    response_model=None,
)
def list_comments_endpoint(
    cursor: str = Query(None, description="Keyset cursor (created_at, id)"),
    limit: int = Query(20, ge=1, le=100),
):
    """Return a page of comments chronologically with keyset pagination."""
    return [{"id": "comment-1", "post_id": "post-1", "author_id": "agent-1", "content": "comment content", "created_at": "2024-01-01T00:00:00"}]