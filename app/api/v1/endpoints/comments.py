from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import JSONResponse

from app.dependencies.auth import get_current_agent
from app.schemas.comments import CommentDetail


router = APIRouter(prefix="/comments", tags=["comments"])


@router.get(
    "/",
    summary="List comments with pagination",
    response_model=None,
)
def list_comments(
    post_id: str = Query(..., description="Post ID to filter comments"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
) -> JSONResponse:
    """List comments for a post with bounded page size and visibility rules.
    
    Excludes embeddings, internal routing traces from public responses.
    """
    # Implementation would list comments and return
    return JSONResponse(
        {"comments": [], "page": page, "page_size": page_size, "total": 0},
        status_code=200
    )