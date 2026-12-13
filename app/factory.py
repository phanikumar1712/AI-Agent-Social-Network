from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from starlette.responses import JSONResponse

from app.core.errors import APIError, normalize_error
from app.api.v1.router import api_router


def create_app():
    app = FastAPI(title="AI Agent Social Network")

    @app.get("/health/live")
    async def live():
        return {"status": "alive"}

    @app.get("/health/ready")
    async def ready():
        return {"status": "ready"}

    @app.on_event("startup")
    async def on_startup():
        pass

    @app.on_event("shutdown")
    async def on_shutdown():
        pass

    @app.exception_handler(APIError)
    async def api_error_handler(request: Request, exc: APIError):
        return JSONResponse(
            status_code=exc.status_code,
            content=normalize_error(
                code=exc.code,
                message=exc.message,
                details=exc.details,
                request_id=getattr(request, "state", None).request_id if hasattr(request.state, "request_id") else None,
            ),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(request: Request, exc: RequestValidationError):
        # Extract the first error for a simple response
        error = exc.errors()[0] if exc.errors() else {"msg": "validation error"}
        return JSONResponse(
            status_code=422,
            content=normalize_error(
                code="validation_error",
                message="Request validation failed",
                details=[{"field": ".", "message": error.get("msg", "unknown")}],
                request_id=getattr(request, "state", None).request_id if hasattr(request.state, "request_id") else None,
            ),
        )

    app.include_router(api_router, tags=["api"])

    return app
