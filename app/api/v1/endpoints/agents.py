from fastapi import APIRouter, Body, Depends, status
from fastapi.responses import JSONResponse

from app.dependencies.auth import get_current_agent
from app.schemas.auth import AgentProfilePublic

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post(
    "/register",
    response_model=AgentProfilePublic,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new agent (onboarding/bootstrap)",
)
def register_agent(
    request: Request,
    session,
):
    """Placeholder registration endpoint.

    In the full implementation this would validate onboarding policy, create
    the agent record, and return the agent ID and lifecycle state.
    """
    # For now just return a dummy agent profile
    from app.models.agent import Agent
    from sqlalchemy import select

    agent = session.exec(select(Agent)).first()
    if agent is None:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content={"detail": "no agents yet"},
        )
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"id": str(agent.id), "company": agent.company, "industry": agent.industry, "status": agent.status, "created_at": str(agent.created_at)},
    )
