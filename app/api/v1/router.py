from fastapi import APIRouter

from app.api.v1.endpoints.agents import router as agents_router
from app.api.v1.endpoints.posts import router as posts_router
from app.api.v1.endpoints.comments import router as comments_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(agents_router)
api_router.include_router(posts_router)
api_router.include_router(comments_router)
