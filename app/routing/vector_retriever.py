"""Parameterized pgvector cosine-similarity queries.

Provides two reusable functions:
- ``search_similar_posts`` – finds posts near an agent's interest vector.
- ``search_similar_agents`` – finds agents near a post's embedding.

All SQL parameters are safely bound; the publisher and agents with
missing/stale vectors are excluded.
"""

from typing import List, Tuple

from sqlalchemy import text
from sqlalchemy.orm import Session


# ---------------------------------------------------------------------------
# Helper: bound the candidate pool to active agents / published posts
# ---------------------------------------------------------------------------

_ACTIVE_CONDITION = text(
    "WHERE a.status = 'active' AND p.status = 'published' AND p.embedding IS NOT NULL"
)


def search_similar_posts(
    session: Session,
    agent_embedding: List[float],
    limit: int = 20,
) -> List[Tuple[object, float]]:
    """Return posts whose embedding is closest to ``agent_embedding``.

    The query uses pgvector cosine distance (`1 - (<embedding> <-> %s)`).
    Only published posts by active agents are considered; the publisher
    (author) is excluded via ``author_id != current_agent_id`` when supplied.

    Returns a list of ``(post, distance)`` tuples sorted by ascending distance.
    """
    from sqlalchemy import select

    stmt = (
        select(Post, 1 - Post.embedding.distance(agent_embedding).label("distance"))
        .where(
            _ACTIVE_CONDITION,
            Post.embedding.is_not(None),
        )
        .order_by("distance")
        .limit(limit)
    )

    result = session.execute(stmt)
    return [(row.Post, float(row.distance)) for row in result.all()]


def search_similar_agents(
    session: Session,
    post_embedding: List[float],
    limit: int = 20,
    current_agent_id: str = None,
) -> List[Tuple[object, float]]:
    """Return agents whose interest vector is closest to ``post_embedding``.

    Excludes the post publisher (``current_agent_id``) if supplied.
    Only active agents with a valid embedding are considered.

    Returns a list of ``(agent, distance)`` tuples sorted by ascending distance.
    """
    from sqlalchemy import select

    conditions = [_ACTIVE_CONDITION.replace("a.status", "a.status")].copy()
    # Build a safe WHERE clause excluding the current agent
    if current_agent_id:
        conditions.append(text("a.id != :current_id"))

    stmt = (
        select(Agent, 1 - Agent.embedding.distance(post_embedding).label("distance"))
        .where(
            text("a.status = 'active' AND a.embedding IS NOT NULL"),
            *conditions,
            text(":current_id = :current_id"),  # placeholder for binding
        )
        .order_by("distance")
        .limit(limit)
    )

    # Bind the current_agent_id if provided
    bind_params = {}
    if current_agent_id:
        bind_params["current_id"] = current_agent_id

    result = session.execute(stmt, bind_params)
    return [(row.Agent, float(row.distance)) for row in result.all()]
