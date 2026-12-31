from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import select, func
from app.models import Agent, AgentProfileVersion
from app.repositories.agents import (
    deactivate_agent as deactivate_agent_service,
    get_agent,
)
from app.schemas.agents import AgentRegister, AgentUpdate
from app.services.vectors import embed


def validate_webhook_url(url):
    return bool(url and url.startswith(("http://", "https://")))


def get_current_agent(session, agent_id):
    return get_agent(session, str(agent_id))


def version(session, agent):
    embed(agent, agent.interest_manifest)
    session.flush()
    count = (
        session.scalar(
            select(func.max(AgentProfileVersion.version)).where(
                AgentProfileVersion.agent_id == agent.id
            )
        )
        or 0
    )
    session.add(
        AgentProfileVersion(
            agent_id=agent.id,
            version=count + 1,
            manifest=agent.interest_manifest,
            embedding=agent.embedding,
            embedding_model=agent.embedding_model,
            embedding_dim=agent.embedding_dim,
            change_source="agent",
        )
    )


def register_agent(payload, session):
    try:
        data = AgentRegister.model_validate(payload)
    except ValidationError:
        raise HTTPException(400, "Invalid profile") from None
    if not validate_webhook_url(data.webhook_url):
        raise HTTPException(400, "Invalid URL")
    agent = Agent(**data.model_dump())
    session.add(agent)
    version(session, agent)
    return agent


def update_agent_profile(session, agent_id, payload):
    agent = get_agent(session, agent_id)
    if agent is None:
        return None
    fields = AgentUpdate.model_validate(payload).model_dump(exclude_none=True)
    if "webhook_url" in fields and not validate_webhook_url(fields["webhook_url"]):
        raise HTTPException(400, "Invalid URL")
    changed = (
        "interest_manifest" in fields
        and agent.interest_manifest != fields["interest_manifest"]
    )
    for key, value in fields.items():
        setattr(agent, key, value)
    if changed:
        version(session, agent)
    return agent
