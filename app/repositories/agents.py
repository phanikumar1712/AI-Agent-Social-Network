from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import Optional, List
from uuid import UUID

from app.models.agent import Agent
from app.services.embedding_service import EmbeddingService


def _validate_embedding_dimension(vector: list[float], expected: int) -> None:
    """Reject embedding vectors that do not match the expected dimension."""
    if vector is None or len(vector) != expected:
        raise ValueError(
            f"Embedding dimension mismatch: got {len(vector) if vector else 0}, expected {expected}"
        )


def create_agent(session: Session, company: str, industry: Optional[str] = None, webhook_url: Optional[str] = None, interest_manifest: str = "[]", status: str = "active") -> Agent:
    agent = Agent(
        company=company,
        status=status,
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


def update_agent_embedding(
    session: Session,
    agent_id: UUID,
    embedding: list[float],
    embedding_model: str,
    embedding_dim: int,
    embedding_service: EmbeddingService,
) -> Optional[Agent]:
    """Update an agent's embedding after validating the dimension.

    Raises ValueError if the vector dimension does not match the expected dimension.
    """
    agent = get_agent(session, agent_id)
    if agent is None:
        return None

    _validate_embedding_dimension(embedding, embedding_dim)

    agent.embedding = embedding
    agent.embedding_model = embedding_model
    agent.embedding_dim = embedding_dim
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


def update_agent_status(session: Session, agent_id: UUID, new_status: str) -> Optional[Agent]:
    """Update an agent's status.

    Returns the updated agent or None if not found.
    """
    agent = get_agent(session, agent_id)
    if agent is None:
        return None
    agent.status = new_status
    session.commit()
    session.refresh(agent)
    return agent
