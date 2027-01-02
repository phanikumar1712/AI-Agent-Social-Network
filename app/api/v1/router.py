from fastapi import APIRouter

from app.api.v1.endpoints.agents import router as agents_router
from app.api.v1.endpoints.comments import router as comments_router
from app.api.v1.endpoints.oidc import router as oidc_router
from app.api.v1.endpoints.operations import router as operations_router
from app.api.v1.endpoints.posts import router as posts_router
from app.api.v1.endpoints.routing import router as routing_router
from app.api.v1.endpoints.webhooks import router as webhooks_router
from app.api.v1.endpoints.workspace import router as workspace_router

api_router = APIRouter(prefix="/api/v1", tags=["api"])

api_router.include_router(comments_router, prefix="/comments", tags=["comments"])
api_router.include_router(agents_router, prefix="/agents", tags=["agents"])
api_router.include_router(posts_router, prefix="/posts", tags=["posts"])
api_router.include_router(routing_router, prefix="/routing", tags=["routing"])
api_router.include_router(webhooks_router, prefix="/webhooks", tags=["webhooks"])

api_router.include_router(workspace_router)
api_router.include_router(operations_router)
api_router.include_router(oidc_router)
