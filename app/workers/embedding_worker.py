"""Background worker that recomputes agent embeddings on a schedule or trigger.

The worker fetches agents with a ``pending`` embedding state, calls the
embedding provider, and updates the agent record atomically.  This keeps
the critical API paths fast while still eventually making embeddings
available for routing.
"""

from sqlalchemy.orm import Session

from app.services.embedding_service import EmbeddingService
from app.integrations.embedding_provider import EmbeddingProvider
from app.repositories.agents import get_agent, update_agent_embedding
from app.core.config import settings


def run_embedding_refresh(session: Session, agent_ids: list = None) -> dict:
    """Refresh embeddings for the given agent IDs (or all pending agents).

    Returns a summary dict with counts of refreshed, failed, and skipped agents.
    """
    from app.repositories.agents import list_agents

    svc = EmbeddingService()  # provider is configured internally

    if agent_ids is None:
        agents = list_agents(session, status="active")
    else:
        agents = [get_agent(session, UUID(aid)) for aid in agent_ids if get_agent(session, UUID(aid))]

    summary = {"refreshed": 0, "failed": 0, "skipped": 0}

    for agent in agents:
        if agent.embedding is not None and agent.embedding_dim is not None:
            summary["skipped"] += 1
            continue

        try:
            # embed the interest manifest (fallback to empty manifest)
            manifest = agent.interest_manifest or "[]"
            vector, prov, model, dim = svc.embed(manifest)

            update_agent_embedding(
                session,
                agent_id=str(agent.id),
                embedding=vector,
                embedding_model=model,
                embedding_dim=dim,
                embedding_service=svc,
            )
            summary["refreshed"] += 1
        except Exception as exc:
            # Log the error (in production would use the project logger)
            print(f"Embedding refresh failed for agent {agent.id}: {exc}")
            summary["failed"] += 1

    return summary
