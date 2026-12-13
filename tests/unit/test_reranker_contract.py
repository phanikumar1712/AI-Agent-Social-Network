"""Unit tests for the provider‑neutral reranker contract."""

import pytest

from app.integrations.reranker_provider import RerankerProvider


class DummyReranker:
    """Fake provider that returns deterministic scores."""

    def rerank(
        self,
        post_text: str,
        candidates: list,
        max_candidates: int = 20,
    ):
        results = [
            (cid, 1.0 / (i + 1), "dummy", "dummy-model")
            for i, (cid, _) in enumerate(candidates[:max_candidates])
        ]
        return results, None


def test_dummy_reranker_returns_sorted_scores():
    """A dummy reranker should return results sorted by score descending."""
    provider = DummyReranker()
    candidate_ids = ["c-1", "c-2", "c-3"]
    results, error = provider.rerank(
        post_text="test post",
        candidates=[("c-1", {}), ("c-2", {}), ("c-3", {})],
        max_candidates=3,
    )
    assert error is None
    assert len(results) == 3
    # Scores should be 1.0, 0.5, 0.333...
    assert results[0][1] >= results[1][1] >= results[2][1]
