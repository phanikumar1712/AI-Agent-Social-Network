from fastapi import APIRouter

from app.api.v1.endpoints.agents import router as agents_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(agents_router)
