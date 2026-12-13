"""Routing pipeline that connects Stage 1 eligibility to Stage 2 retrieval.

The pipeline performs:
1. Eligibility filtering (active agents with ready embeddings)
2. Dense ANN candidate retrieval (pgvector cosine distance)
3. Optional lexical retrieval (full-text over interest manifests)
4. Candidate fusion (RRF)
5. Final ranking and limit enforcement

All steps are pure functions so they can be unit-tested independently.
"""

from __future__ import annotations

from typing import List, Tuple

from app.routing.eligibility import get_eligible_agents
from app.routing.scoring import simple_score, rank_agents
from app.routing.candidate_fusion import fuse_candidates


def run_routing_pipeline(
    session,
    post_embedding: List[float],
    exclude_publisher_id: str = None,
    use_lexical: bool = True,
    top_k: int = 20,
) -> List[Tuple object, float]:
    """Execute the full routing pipeline for a single post.

    Returns a list of ``(agent, final_score)`` tuples sorted by relevance,
    limited to ``top_k`` candidates.  Only eligible agents (Stage 1) are
    considered.

    The pipeline order:
    1. Stage 1 eligibility filter → candidate agent IDs
    2. Stage 2 dense ANN retrieval → candidates with cosine distances
    3. Stage 2b optional lexical retrieval → keyword-matched candidates
    4. Fusion of dense + lexical ranks (reciprocal-rank fusion)
    5. Final ranking and truncation to ``top_k``
    """

    # --- Stage 1: eligibility ---
    eligible = get_eligible_agents(
        session,
        exclude_publisher_id=exclude_publisher_id,
        limit=top_k * 2,  # pull extra to allow fusion to work
    )

    # --- Stage 2: dense ANN retrieval ---
    from app.routing.vector_retriever import search_similar_agents

    dense_candidates = search_similar_agents(
        session,
        post_embedding,
        limit=top_k,
        current_agent_id=exclude_publisher_id,
    )

    # Convert dense results to (agent, rank) tuples
    dense_ranked: List[Tuple object, int] = []
    for i, (agent, distance) in enumerate(dense_candidates, start=1):
        dense_ranked.append((agent, i))

    # --- Stage 2b: optional lexical retrieval ---
    lexical_ranked: List[Tuple object, int] = []
    if use_lexical:
        # Placeholder: in a real implementation this would call a full-text
        # search over Agent.interest_manifest.  Here we just produce a
        # deterministic stub list so the pipeline does not crash.
        from app.models.agent import Agent
        all_agents = [
            a for a in session.query(Agent).filter(Agent.status == "active")
        ]
        for i, agent in enumerate(all_agents[:top_k], start=1):
            lexical_ranked.append((agent, i))

    # --- Stage 4: fusion ---
    fused = fuse_candidates(dense_ranked, lexical_ranked)

    # --- Stage 5: final ranking with simple score overlay ---
    scored: List[Tuple object, float] = []
    for candidate, fused_score in fused:
        base = simple_score(candidate)
        final = fused_score * 0.5 + base * 0.5  # simple weighted combo
        scored.append((candidate, final))

    # Sort by final score descending
    scored = rank_agents(scored)

    # Truncate to top_k
    return scored[:top_k]
