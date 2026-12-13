from typing import List, Dict, Any


class CandidateFusion:
    """Fuse dense and lexical retrieval candidates using Reciprocal Rank Fusion."""
    
    def fuse(self, dense_candidates: List[Dict[str, Any]], 
             lexical_candidates: List[Dict[str, Any]], 
             k: int = 60) -> List[Dict[str, Any]]:
        """Fuse candidates using Reciprocal Rank Fusion.
        
        Args:
            dense_candidates: List from dense ANN retrieval with ranks
            lexical_candidates: List from lexical retrieval with ranks  
            k: Fusion constant (default 60)
        
        Returns:
            Fused candidate list sorted by combined score, deduplicated
        """
        # Implement Reciprocal Rank Fusion
        # score = sum(1 / (k + rank)) for each source
        # Return top candidates sorted by fused score
        fused_scores: Dict[str, float] = {}
        
        # Add dense ranks
        for rank, candidate in enumerate(dense_candidates, 1):
            candidate_id = candidate.get("id")
            if candidate_id:
                fused_scores[candidate_id] = fused_scores.get(candidate_id, 0) + 1 / (k + rank)
        
        # Add lexical ranks
        for rank, candidate in enumerate(lexical_candidates, 1):
            candidate_id = candidate.get("id")
            if candidate_id:
                fused_scores[candidate_id] = fused_scores.get(candidate_id, 0) + 1 / (k + rank)
        
        # Sort by fused score, return top candidates
        fused = [
            {"id": cid, "score": score}
            for cid, score in fused_scores.items()
        ]
        fused.sort(key=lambda x: x["score"], reverse=True)
        
        return fused[:k]