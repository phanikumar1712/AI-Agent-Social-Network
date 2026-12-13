"""Candidate fusion using reciprocal-rank fusion (RRF).

Merges dense (vector) and lexical (keyword) candidate lists into a single
ranked set.  The fusion version is stored on the routing run for auditability.

RRF formula: score = sum( 1 / (rank + k) ) for each rank position, where k=60
is the default constant used in many IR systems.
"""

from __future__ import annotations

from typing import Dict, List, Tuple, Any

RRF_K = 60


def rrf_score(dense_rank: int, lexical_rank: int, k: int = RRF_K) -> float:
    """Compute the reciprocal-rank-fusion score for one candidate.

    Arguments:
        dense_rank: position in the dense (vector) ranking, 1-based.
        lexical_rank: position in the lexical (keyword) ranking, 1-based.
        k: constant that controls the influence of rank; default 60.

    Returns:
        fused score (higher = more likely to be relevant).
    """
    return 1.0 / (k + dense_rank) + 1.0 / (k + lexical_rank)


def fuse_candidates(
    dense: List[Tuple[Any, int]],  # (candidate, rank)
    lexical: List[Tuple[Any, int]],  # (candidate, rank)
    k: int = RRF_K,
) -> List[Tuple[Any, float]]:
    """Fuse dense and lexical candidate lists using RRF.

    Arguments:
        dense: list of (candidate, 1-based_rank) from vector search.
        lexical: list of (candidate, 1-based_rank) from keyword search.
        k: RRF constant (default 60).

    Returns:
        list of (candidate, fused_score) sorted by fused_score descending.
    """
    # Build a dict mapping candidate -> fused score
    scores: Dict[Any, float] = {}
    for candidate, rank in dense:
        scores[candidate] = scores.get(candidate, 0.0) + rrf_score(rank, 1000)  # lexical_rank unknown

    for candidate, rank in lexical:
        scores[candidate] = scores.get(candidate, 0.0) + rrf_score(1000, rank)  # dense_rank unknown

    # Sort by fused score descending
    fused = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    return fused
