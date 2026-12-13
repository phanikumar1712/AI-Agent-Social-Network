from sqlalchemy.orm import Session
from sqlalchemy import select
from uuid import UUID

from app.models.agent_profile_version import AgentProfileVersion


def create_profile_version(session: Session, agent_id: UUID, manifest: str) -> AgentProfileVersion:
    """Create a new profile version record for the given agent.

    The manifest (JSON string) and timestamp are stored so that history
    can be audited and embeddings can be recomputed version‑aware.
    """
    version = AgentProfileVersion(
        agent_id=agent_id,
        manifest=manifest,
    )
    session.add(version)
    session.commit()
    session.refresh(version)
    return version
