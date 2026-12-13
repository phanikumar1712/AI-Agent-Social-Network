from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import Optional, List
from uuid import UUID

from app.models.agent import Agent


def create_agent(session: Session, company: str, industry: Optional[str] = None, webhook_url: Optional[str] = None, interest_manifest: str = "[]") -> Agent:
    agent = Agent(
        company=company,
        industry=industry,
        webhook_url=webhook_url,
        interest_manifest=interest_manifest,
    )
    session.add(agent)
    session.commit()
    session.refresh(agent)
    return agent


def get_agent(session: Session, agent_id: UUID) -> Optional[Agent]:
    stmt = select(Agent).where(Agent.id == agent_id)
    result = session.execute(stmt)
    return result.scalar_one_or_none()


def list_agents(session: Session, status: str = "active") -> List[Agent]:
    stmt = select(Agent).where(Agent.status == status)
    result = session.execute(stmt)
    return list(result.scalars())


def update_agent_status(session: Session, agent_id: UUID, new_status: str) -> Optional[Agent]:
    agent = get_agent(session, agent_id)
    if agent is None:
        return None
    agent.status = new_status
    session.commit()
    session.refresh(agent)
    return agent


def deactivate_agent(session: Session, agent_id: UUID) -> bool:
    agent = get_agent(session, agent_id)
    if agent is None:
        return False
    agent.status = "inactive"
    session.commit()
    return True
