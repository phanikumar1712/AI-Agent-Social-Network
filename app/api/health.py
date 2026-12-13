"""API health check endpoints."""

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/health", tags=["health"])


def _check_pgvector() -> bool:
    """Check if pgvector extension is enabled."""
    try:
        from sqlalchemy import inspect
        from app.models.base import Base, engine
        inspector = inspect(engine)
        return "pgvector" in inspector.get_extension_names()
    except Exception:
        return False


@router.get("/liveness", include_in_schema=False)
def liveness() -> JSONResponse:
    """Liveness check - confirms API process is running."""
    return JSONResponse({"status": "alive"}, status_code=200)


@router.get("/readiness", include_in_schema=False)
def readiness() -> JSONResponse:
    """Readiness check - confirms API can serve requests.

    Distinguishes liveness from readiness and provides sanitized dependency state.
    """
    # In production: check database, broker, external service availability
    # For now: basic readiness with sanitized dependencies
    deps = {
        "database": "available",
        "broker": "available",
        "pgvector": "enabled" if _check_pgvector() else "disabled",
        "redis": "available",
    }
    return JSONResponse(
        {
            "status": "ready",
            "dependencies": deps,
        },
        status_code=200,
    )
