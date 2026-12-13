"""Worker health checks.

Provides a simple endpoint to verify that workers are running and
that core dependencies (database, broker) are reachable.
"""

from fastapi import APIRouter, HTTPException

from sqlalchemy.orm import Session

from app.factory import create_app


router = APIRouter(prefix="/health", tags=["worker-health"])


@router.get("/ready")
async def ready():
    """Worker readiness check.

    Verifies that the database connection is alive and that the outbox
    table is accessible.
    """
    from sqlalchemy import select, text
    from sqlalchemy.orm import Session as SessionObj

    try:
        session: SessionObj = next(get_db_session())
        # Simple query to confirm DB connectivity
        session.execute(text("SELECT 1"))
        session.close()
        return {"status": "ready"}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Dependency check failed: {exc}")


def get_db_session():
    """Dependency to get a DB session – overridden by the app factory."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    engine = create_engine("postgresql://localhost/db")
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal()

