"""Simple scoring helpers for routing candidates.

Currently a stub – future work will add relevance features such as
recency, preference weighting, and hybrid dense/lexical scores.
"""

from __future__ import annotations

from typing import Dict, List, Tuple


def simple_score(agent, post_embedding: List[float] = None) -> float:
    """Return a basic eligibility score for an agent.

    In the current implementation the score is just the embedding dimension
    match (1 if 384‑dim, 0 otherwise).  Future commits will enrich this.
    """
    if agent.embedding_dim == 384:
        return 1.0
    return 0.0


def rank_agents(
    agents: List[Tuple[Agent, float]],
    post_embedding: List[float] = None,
) -> List[Tuple[Agent, float]]:
    """Rank a list of ``(agent, score)`` tuples by score descending.

    Returns the same list sorted so that agents with higher scores appear first.
    """
    return sorted(agents, key=lambda pair: pair[1], reverse=True)
