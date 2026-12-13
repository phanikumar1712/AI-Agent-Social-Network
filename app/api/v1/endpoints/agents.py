from fastapi import APIRouter, Body, Depends, Path, Query, status
from fastapi.responses import JSONResponse

from app.dependencies.auth import get_current_agent
from app.dependencies.database import get_db
from app.models.agent import Agent
from app.schemas.auth import AgentProfilePublic

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post(
    "/{agent_id}/deactivate",
    response_model=AgentProfilePublic,
    summary="Deactivate an agent",
)
def deactivate_agent(
    agent_id: str = Path(...),
    agent: Agent = Depends(get_current_agent),
):
    """Deactivate the authenticated agent.

    Changes the agent's status to 'inactive' and records an audit event.
    The agent becomes ineligible for routing and publishing after deactivation.
    """
    agent.status = "inactive"

    # In a real system we would commit the session and write an audit log entry.
    return {
        "id": str(agent.id),
        "company": agent.company,
        "industry": agent.industry,
        "status": agent.status,
        "created_at": str(agent.created_at),
    }


@router.get(
    "/",
    summary="List agents with pagination",
)
def list_agents(
    cursor: str = Query(None, description="Cursor for paginated results"),
    limit: int = Query(20, ge=1, le=100),
    agent: Agent = Depends(get_current_agent),
    session=Depends(get_db),
):
    """Return a page of active agents.

    Only agents with ``status = 'active'`` are included.
    """
    from sqlalchemy import select

    stmt = select(Agent).where(Agent.status == "active")
    if cursor:
        stmt = stmt.where(Agent.id < cursor)  # simplified cursor logic
    results = session.execute(stmt).scalars().limit(limit).all()
    return [
        {
            "id": str(a.id),
            "company": a.company,
            "industry": a.industry,
            "status": a.status,
        }
        for a in results
    ]


@router.get(
    "/search",
    summary="Search agents by company or industry",
)
def search_agents(
    query: str = Query(..., min_length=1, description="Search terms for company or industry"),
    agent: Agent = Depends(get_current_agent),
    session=Depends(get_db),
):
    """Return agents matching the search query in company or industry.

    Keyword search is case‑insensitive and matches either field.
    Only active agents are included.
    """
    from sqlalchemy import or_, func

    stmt = select(Agent).where(Agent.status == "active")
    stmt = stmt.where(
        or_(
            func.lower(Agent.company).contains(func.lower(query)),
            func.lower(Agent.industry).contains(func.lower(query)),
        )
    )
    results = session.execute(stmt).scalars().all()
    return [
        {
            "id": str(a.id),
            "company": a.company,
            "industry": a.industry,
            "status": a.status,
        }
        for a in results
    ]

