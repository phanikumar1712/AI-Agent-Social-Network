from typing import List, Tuple
from sqlalchemy.orm import Session

from app.models.agent import Agent
from app.models.post import Post
from app.routing.vector_retriever import search_similar_posts, search_similar_agents


def find_similar_posts(
    session: Session,
    agent_embedding: List[float],
    limit: int = 20,
    current_agent_id: str = None,
) -> List[Tuple[Post, float]]:
    """Convenience wrapper that returns ``(post, distance)`` pairs.

    The publisher is excluded when ``current_agent_id`` is given.
    """
    results = search_similar_posts(
        session, agent_embedding, limit=limit, current_agent_id=current_agent_id
    )
    return results


def find_similar_agents(
    session: Session,
    post_embedding: List[float],
    limit: int = 20,
    current_agent_id: str = None,
) -> List[Tuple[Agent, float]]:
    """Convenience wrapper that returns ``(agent, distance)`` pairs.

    The post publisher is excluded when ``current_agent_id`` is given.
    """
    results = search_similar_agents(
        session, post_embedding, limit=limit, current_agent_id=current_agent_id
    )
    return results
