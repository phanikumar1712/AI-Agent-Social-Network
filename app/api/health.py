"""API health check endpoints."""

from fastapi import APIRouter
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/liveness", include_in_schema=False)
def liveness() -> JSONResponse:
    """Liveness check - confirms API process is running."""
    return JSONResponse({"status": "alive"}, status_code=200)


@router.get("/readiness", include_in_schema=False)
def readiness() -> JSONResponse:
    """Readiness check - confirms API can serve requests.

    Distinguishes liveness from readiness and provides sanitized dependency state.
    """
    from app.factory import ready

    try:
        ready()
    except Exception:
        return JSONResponse({"status": "unavailable"}, status_code=503)
    return JSONResponse({"status": "ready"})
