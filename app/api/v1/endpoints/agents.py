from fastapi import APIRouter, Depends, Header, HTTPException
from app.dependencies.auth import (
    Database,
    Principal,
    digest,
    require_registration,
    require_owner,
    lock_active_agent,
)
from app.models import AuditLog
from app.schemas.agents import AgentRegister, AgentUpdate
from app.services import agent_service, destinations
from app.services.keys import signing_key

router = APIRouter(tags=["agents"])


def profile(agent):
    return {
        "agent_id": agent.id,
        "company": agent.company,
        "industry": agent.industry,
        "status": agent.status,
        "interest_manifest": agent.interest_manifest,
    }


@router.post("/", status_code=201, dependencies=[Depends(require_registration)])
def register(
    data: AgentRegister,
    db: Database,
    x_agent_token: str = Header(min_length=32, max_length=128),
    x_webhook_secret: str = Header(min_length=32, max_length=128),
):
    if x_agent_token == x_webhook_secret:
        raise HTTPException(422, "Use independent credentials")
    destinations.resolve(data.webhook_url)
    agent = agent_service.register_agent(data, db)
    agent.token_hash = digest(x_agent_token)
    db.add(signing_key(agent.id, x_webhook_secret))
    db.add(AuditLog(actor_agent_id=agent.id, action="agent.register"))
    db.commit()
    return profile(agent)


@router.get("/{agent_id}")
def read(agent_id: str, agent: Principal):
    require_owner(agent, agent_id)
    return profile(agent)


@router.patch("/{agent_id}")
def update(agent_id: str, data: AgentUpdate, agent: Principal, db: Database):
    require_owner(agent, agent_id)
    if data.webhook_url:
        destinations.resolve(data.webhook_url)
    lock_active_agent(db, agent)
    agent_service.update_agent_profile(db, agent_id, data)
    db.add(
        AuditLog(
            actor_agent_id=agent.id,
            action="agent.update",
            details={"operator": db.info["operator"]} if "operator" in db.info else {},
        )
    )
    db.commit()
    return profile(agent)


@router.post("/{agent_id}/deactivate")
def deactivate(agent_id: str, agent: Principal, db: Database):
    require_owner(agent, agent_id)
    lock_active_agent(db, agent)
    agent.status = "inactive"
    db.add(AuditLog(actor_agent_id=agent.id, action="agent.deactivate"))
    db.commit()
    return profile(agent)
