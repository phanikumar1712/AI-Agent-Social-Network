from typing import List, Tuple, Dict, Any


def rrf_score(rank1: int, rank2: int, k: int = 60) -> float:
    """Compute Reciprocal Rank Fusion score for two ranks.

    Args:
        rank1: Rank from dense retrieval source
        rank2: Rank from lexical retrieval source
        k: Fusion constant (default 60)

    Returns:
        Combined RRF score
    """
    return 1 / (k + rank1) + 1 / (k + rank2)


def fuse_candidates(dense_candidates: List[Tuple[str, int]], 
                    lexical_candidates: List[Tuple[str, int]], 
                    k: int = 60) -> List[Tuple[str, float]]:
    """Fuse candidates using Reciprocal Rank Fusion.

    Args:
        dense_candidates: List of (candidate_id, rank) tuples from dense retrieval
        lexical_candidates: List of (candidate_id, rank) tuples from lexical retrieval
        k: Fusion constant (default 60)

    Returns:
        List of (candidate_id, combined_score) tuples, deduplicated, sorted by score
    """
    fused_scores: Dict[str, float] = {}

    # Add dense ranks
    for candidate_id, rank in dense_candidates:
        if candidate_id:
            fused_scores[candidate_id] = fused_scores.get(candidate_id, 0) + 1 / (k + rank)

    # Add lexical ranks
    for candidate_id, rank in lexical_candidates:
        if candidate_id:
            fused_scores[candidate_id] = fused_scores.get(candidate_id, 0) + 1 / (k + rank)

    # Sort by fused score, return deduplicated candidates
    fused = [(cid, score) for cid, score in fused_scores.items()]
    fused.sort(key=lambda x: x[1], reverse=True)

    return fused[:k]


class CandidateFusion:
    """Fuse dense and lexical retrieval candidates using Reciprocal Rank Fusion."""
    
    def fuse(self, dense_candidates: List[Tuple[str, int]], 
             lexical_candidates: List[Tuple[str, int]], 
             k: int = 60) -> List[Tuple[str, float]]:
        """Fuse candidates using Reciprocal Rank Fusion.

        Args:
            dense_candidates: List of (candidate_id, rank) tuples from dense retrieval
            lexical_candidates: List of (candidate_id, rank) tuples from lexical retrieval
            k: Fusion constant (default 60)

        Returns:
            List of (candidate_id, combined_score) tuples, deduplicated, sorted by score
        """
        return fuse_candidates(dense_candidates, lexical_candidates, k)