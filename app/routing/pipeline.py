"""Routing pipeline that processes candidates and creates delivery jobs."""

from typing import List, Dict, Any


class RoutingPipeline:
    """Pipeline that processes routing decisions and creates delivery jobs."""
    
    def __init__(self, eligibility_rules, scoring, vector_retriever=None):
        self.eligibility_rules = eligibility_rules
        self.scoring = scoring
        self.vector_retriever = vector_retriever
    
    def run(self, post_context: Dict[str, Any], candidates: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Run the routing pipeline on candidate list.

        Returns dict with selected candidates and delivery job info.
        """
        # Step 1: Apply eligibility rules
        eligible = [c for c in candidates if self.eligibility_rules.is_eligible(c, post_context)]
        
        # Step 2: Score eligible candidates
        if eligible and self.vector_retriever:
            # Get vectors for scoring
            scored = self._score_candidates(eligible, post_context)
        else:
            scored = eligible or []
        
        # Step 3: Select candidates based on threshold and max_recipients
        selected = self.scoring.select_candidates(
            [c.get("score", 0.5) for c in scored], 
            [c.get("id") for c in scored]
        )
        
        # Step 4: Create delivery jobs for selected candidates
        delivery_info = self._create_delivery_jobs(selected["selected"])
        
        return {
            "selected_candidates": selected["selected"],
            "delivery_jobs": delivery_info,
            "excluded_count": selected["excluded_count"],
        }
    
    def _score_candidates(self, candidates: List[Dict[str, Any]], post_context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Score candidates using vector retriever and scoring normalizer."""
        scored = []
        for candidate in candidates:
            # Get candidate vector and compute similarity
            vector = candidate.get("vector")
            if vector and self.vector_retriever:
                # Compute cosine similarity
                similarity = self._compute_similarity(vector, post_context.get("vector", []))
                candidate["score"] = vector if isinstance(vector, float) else 0.5
            scored.append(candidate)
        return scored
    
    def _compute_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Compute cosine similarity between two vectors."""
        if not vec1 or not vec2:
            return 0.5
        
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = sum(a * a for a in vec1) ** 0.5
        magnitude2 = sum(b * b for b in vec2) ** 0.5
        
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.5
        
        return dot_product / (magnitude1 * magnitude2)
    
    def _create_delivery_jobs(self, selected_candidates: Dict[str, float]) -> List[Dict[str, Any]]:
        """Create delivery jobs for selected candidates.
        
        Returns list of delivery job dicts with stable delivery IDs.
        """
        delivery_jobs = []
        for candidate_id, score in selected_candidates.items():
            delivery_jobs.append({
                "delivery_id": f"del-{candidate_id}",
                "candidate_id": candidate_id,
                "score": score,
                "status": "pending",
            })
        return delivery_jobs