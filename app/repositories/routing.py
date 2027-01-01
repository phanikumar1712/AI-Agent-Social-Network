from sqlalchemy import select, cast
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import load_only
import numpy as np

from app.models.agent import Agent
from app.models.post import Post


def nearest(session, model, embedding, limit, filters=(), *, shortlist=False):
    """Use indexed cosine distance on PostgreSQL and exact ranking in SQLite."""
    query = select(model).where(model.embedding.is_not(None), *filters)
    if session.get_bind().dialect.name == "postgresql":
        if shortlist:
            query = query.options(load_only(model.id, model.interest_manifest))
        distance = model.embedding.cosine_distance(embedding)
        return session.execute(
            query.add_columns(distance).order_by(distance).limit(limit)
        ).all()

    def distance(row):
        v = np.asarray(row.embedding)
        norm = np.linalg.norm(v) * np.linalg.norm(embedding)
        return 1 - float(v @ embedding / norm) if norm else 1

    return sorted(
        ((row, distance(row)) for row in session.scalars(query)),
        key=lambda pair: pair[1],
    )[:limit]


def find_similar_agents(session, embedding, limit=10):
    return [
        row
        for row, _ in nearest(
            session, Agent, embedding, limit, [Agent.status == "active"]
        )
    ]


def find_similar_posts(session, embedding, limit=10):
    return [
        row
        for row, _ in nearest(
            session, Post, embedding, limit, [Post.status == "published"]
        )
    ]


def candidates(db, post, limit):
    """Apply exclusions inside SQL so excluded agents cannot consume the limit."""
    from app.models import AgentBlock, AgentPreference, PlatformPolicy

    excluded = {
        industry
        for policy in db.scalars(select(PlatformPolicy))
        for industry in policy.excluded_industries
    }
    blocked = select(AgentBlock.blocked_agent_id).where(
        AgentBlock.agent_id == post.author_id
    )
    reverse = select(AgentBlock.agent_id).where(
        AgentBlock.blocked_agent_id == post.author_id
    )
    if db.get_bind().dialect.name == "postgresql":
        # Use the unique preference index instead of loading all channel lists.
        disabled = (
            select(AgentPreference.agent_id)
            .where(
                AgentPreference.agent_id == Agent.id,
                ~cast(AgentPreference.allowed_channels, JSONB).contains(["webhook"]),
            )
            .exists()
        )
        enabled = ~disabled
    else:
        enabled = Agent.id.not_in(
            [
                pref.agent_id
                for pref in db.scalars(select(AgentPreference))
                if "webhook" not in pref.allowed_channels
            ]
        )
    filters = [
        Agent.status == "active",
        Agent.id != post.author_id,
        Agent.embedding_model == post.embedding_model,
        Agent.embedding_dim == post.embedding_dim,
        Agent.webhook_url.is_not(None),
        Agent.id.not_in(blocked),
        Agent.id.not_in(reverse),
        Agent.industry.not_in(excluded),
        enabled,
    ]
    return nearest(db, Agent, post.embedding, limit, filters, shortlist=True)
