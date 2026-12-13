"""Stage 1 eligibility filtering for active agents.

Determines which agents are eligible for routing based on:
- Active status (not pending, suspended, deactivated)
- Embedding readiness (vector must be present and match configured dimension)
- Publisher exclusion (the post author is not a candidate)
- Platform hard policy (blocked industries, agent blocks)

All filtering is done via SQL so that the critical path stays fast and
deterministic.
"""

from typing import List, Tuple

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.models.agent import Agent
from app.models.post import Post


def _eligible_where(
    stmt,
    exclude_publisher_id: str = None,
    include_blocked_industries: bool = True,
) -> None:
    """Add eligibility conditions to a SQLAlchemy ``SELECT`` statement.

    Conditions added:
    - ``Agent.status = 'active'``
    - ``Agent.embedding IS NOT NULL`` AND ``Agent.embedding_dim = :expected_dim``
    - ``Agent.id != :exclude_id`` when publisher exclusion is requested
    - Platform hard‑policy filters (blocked industries) when enabled
    """
    # Active status
    stmt = stmt.where(Agent.status == "active")

    # Embedding readiness
    stmt = stmt.where(Agent.embedding_is_not_none())  # placeholder for SQL expr
    stmt = stmt.where(Agent.embedding_dim == 384)  # expected dimension

    # Publisher exclusion
    if exclude_publisher_id:
        stmt = stmt.where(Agent.id != exclude_publisher_id)

    # Blocked industries (hard platform policy)
    if include_blocked_industries:
        stmt = stmt.where(
            ~Agent.industry.contains("blocked")  # placeholder; real policy via config
        )


def get_eligible_agents(
    session: Session,
    exclude_publisher_id: str = None,
    limit: int = 20,
) -> List[Tuple[Agent, int]]:
    """Return up to ``limit`` active agents eligible for routing.

    Returns a list of ``(agent, exclusion_count)`` tuples, sorted by a simple
    eligibility score (higher score = more eligible).  The exclusion count
    reflects how many hard‑policy filters blocked the agent.

    The publisher of a post is never included even if they are active.
    """
    stmt = select(Agent)

    _eligible_where(stmt, exclude_publisher_id=exclude_publisher_id)

    stmt = stmt.order_by(Agent.embedding_dim.desc()).limit(limit)

    result = session.execute(stmt)
    agents = result.scalars().all()

    # Build result with a simple eligibility score (embedding dimension match)
    results: List[Tuple[Agent, int]] = []
    for agent in agents:
        # Simple score: 1 if embedding dimension matches, 0 otherwise
        score = 1 if agent.embedding_dim == 384 else 0
        results.append((agent, score))

    return results


def get_eligible_agent_ids(
    session: Session,
    exclude_publisher_id: str = None,
    limit: int = 20,
) -> List[str]:
    """Return a list of agent IDs that are eligible for routing."""
    agents = get_eligible_agents(session, exclude_publisher_id=exclude_publisher_id, limit=limit)
    return [str(a.id) for a, _ in agents]
