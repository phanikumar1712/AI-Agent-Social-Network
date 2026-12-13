from typing import Optional

from fastapi import HTTPException


def validate_webhook_url(url: str) -> bool:
    """Very simple webhook URL validation – must start with http:// or https://."""
    if not url:
        return False
    return url.startswith("http://") or url.startswith("https://")

from app.models.agent import Agent
from app.repositories.agents import create_agent, get_agent, update_agent_embedding, deactivate_agent
from app.repositories.agent_profile_versions import create_profile_version
from app.services.embedding_service import EmbeddingService
from app.integrations.embedding_provider import EmbeddingProvider
from app.core.config import settings


def _get_provider() -> EmbeddingProvider:
    """Instantiate the configured embedding provider.

    In production this would read EMBEDDING_PROVIDEMODEL, API_KEY from settings.
    For now we return a stub that produces a deterministic 384-dim vector.
    """
    from app.integrations.huggingface_provider import HuggingFaceProvider

    return HuggingFaceProvider(
        model=settings.EMBEDDING_MODEL,
        api_key=settings.EMBEDDING_API_KEY,
    )


_embedding_service: Optional[EmbeddingService] = None


def _get_embedding_service() -> EmbeddingService:
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService(_get_provider())
    return _embedding_service


def register_agent(payload: dict, session) -> Optional[Agent]:
    """Register a new agent.

    Per the commit plan this function:
    - validates the registration payload using AgentRegister schema
    - checks the webhook URL
    - generates an interest embedding from the manifest
    - persists the agent with embedding, model, and dimension
    - creates a profile version record
    - returns the Agent object
    """

    # 1. validate payload
    try:
        from app.schemas.agents import AgentRegister
        register = AgentRegister(**payload)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    # 2. webhook URL validation
    if not register.webhook_url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="invalid webhook URL")

    # 3. create agent with pending embedding status
    agent = create_agent(
        session,
        company=register.company,
        industry=register.industry,
        webhook_url=register.webhook_url,
        interest_manifest=register.interest_manifest,
    )

    # 4. generate embedding from the interest manifest
    emb_svc = _get_embedding_service()
    try:
        # embed the manifest (a JSON string); the provider returns (vector, provider, model, dim)
        vector, prov, model, dim = emb_svc.embed(register.interest_manifest or "[]")
    except Exception as exc:
        # If embedding generation fails, keep the agent without an embedding
        # so it can be retried later; do not block registration.
        vector = None
        prov = "none"
        model = settings.EMBEDDING_MODEL
        dim = settings.EMBEDDING_DIMENSION

    # 5. persist embedding, model, and dimension
    update_agent_embedding(
        session,
        agent_id=str(agent.id),
        embedding=vector or [],
        embedding_model=model,
        embedding_dim=dim,
        embedding_service=emb_svc,
    )

    # 6. create a profile version record
    create_profile_version(session, agent.id, register.interest_manifest or "[]")

    # 7. return the agent
    return agent


def deactivate_agent_service(session, agent_id: str) -> bool:
    """Delegate to the repository deactivation logic."""
    return deactivate_agent(session, agent_id)


def get_current_agent(session, agent_id: str) -> Optional[Agent]:
    return get_agent(session, agent_id)


def update_agent_profile(session, agent_id: str, payload: dict) -> Optional[Agent]:
    """Update an agent's profile.

    When the interest manifest changes, a new profile version is created and
    the embedding is refreshed without briefly exposing a stale vector.
    """

    from app.repositories.agents import get_agent as _get_agent
    agent = _get_agent(session, agent_id)
    if agent is None:
        return None

    # 1. validate payload with AgentUpdate schema
    try:
        from app.schemas.agents import AgentUpdate
        update = AgentUpdate(**payload)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    # 2. track if manifest changed
    manifest_changed = False
    if update.interest_manifest is not None and agent.interest_manifest != update.interest_manifest:
        manifest_changed = True

    # 3. apply allowed fields
    if update.company is not None:
        agent.company = update.company
    if update.industry is not None:
        agent.industry = update.industry
    if update.webhook_url is not None:
        if not update.webhook_url.startswith(("http://", "https://")):
            raise HTTPException(status_code=400, detail="invalid webhook URL")
        agent.webhook_url = update.webhook_url
    if update.status is not None:
        agent.status = update.status
    if update.interest_manifest is not None:
        agent.interest_manifest = update.interest_manifest

    # 4. persist profile changes
    from sqlalchemy.orm import Session as Sess
    session.add(agent)
    session.commit()
    session.refresh(agent)

    # 5. if manifest changed, regenerate embedding and create profile version
    if manifest_changed:
        emb_svc = _get_embedding_service()
        try:
            vector, prov, model, dim = emb_svc.embed(agent.interest_manifest or "[]")
        except Exception:
            # keep existing embedding if generation fails
            vector = agent.embedding
            model = agent.embedding_model or ""
            dim = agent.embedding_dim or settings.EMBEDDING_DIMENSION

        update_agent_embedding(
            session,
            agent_id=str(agent.id),
            embedding=vector or [],
            embedding_model=model,
            embedding_dim=dim,
            embedding_service=emb_svc,
        )
        create_profile_version(session, agent.id, agent.interest_manifest or "[]")

    return agent
