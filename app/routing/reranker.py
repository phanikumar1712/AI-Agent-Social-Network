from __future__ import annotations

from typing import List, Tuple

from app.integrations.reranker_provider import RerankerProvider


class Reranker:
    """Wrapper that uses a provider‑neutral reranker interface.

    The concrete provider is injected at initialization so that fake/stub
    implementations can be used in tests or when the selected provider is
    changed.
    """

    def __init__(self, provider: RerankerProvider) -> None:
        self.provider = provider

    def rerank(
        self,
        post_text: str,
        candidate_ids: List[str],
        manifests: dict,  # candidate_id -> manifest dict
        max_candidates: int = 20,
    ) -> List[Tuple[str, float, str, str]]:
        """Re-rank candidates for the given post.

        Returns a list of ``(candidate_id, score, provider, model)`` tuples
        sorted by score descending.  If the provider returns an error, the
        method falls back to the simple ``simple_score`` from ``app.routing.scoring``.
        """
        candidates: List[Tuple[str, dict]] = [
            (cid, manifests.get(cid, {})) for cid in candidate_ids if cid in manifests
        ]

        try:
            results, error = self.provider.rerank(
                post_text=post_text,
                candidates=candidates,
                max_candidates=max_candidates,
            )
            if error:
                # Fallback to simple score on provider error
                from app.routing.scoring import simple_score

                results = [
                    (cid, simple_score({}, {}), "fallback", "simple")
                    for cid in candidate_ids
                ]
            else:
                # Ensure results are sorted by score descending and limited
                results.sort(key=lambda r: r[1], reverse=True)
                results = results[:max_candidates]
            return results
        except Exception:
            # Never crash the routing pipeline; fall back gracefully
            from app.routing.scoring import simple_score

            results = [
                (cid, simple_score({}, {}), "fallback", "simple")
                for cid in candidate_ids
            ]
            return results
