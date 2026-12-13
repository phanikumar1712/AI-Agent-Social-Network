from __future__ import annotations

from typing import Protocol, Optional, List, Tuple


class RerankerProvider(Protocol):
    """Adapter contract for reranking a list of candidates.

    The reranker receives the post context and a bounded list of candidate
    manifests (ID + sparse features) and returns structured relevance scores
    plus provider/model metadata.

    Implementations must:
    - Return at most ``max_candidates`` results.
    - Validate that all scores are finite and within ``[0, 1]``.
    - Raise ``ValueError`` for malformed input rather than silently failing.
    - Not depend on privileged tools or secrets in the judge context.
    """

    def rerank(
        self,
        post_text: str,
        candidates: List[Tuple[str, dict]],  # (candidate_id, manifest_dict)
        max_candidates: int = 20,
    ) -> Tuple[List[Tuple[str, float, str, str]], Optional[str]]:
        """Re-rank candidates and return relevance scores.

        Returns:
            ``(results, error)`` where:
            - ``results`` is a list of ``(candidate_id, score, provider, model)``
              sorted by score descending.
            - ``error`` is ``None`` on success, or a descriptive string if the
              call could not be completed.
        """
        ...
