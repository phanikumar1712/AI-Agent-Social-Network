"""Unit tests for the reciprocal-rank-fusion candidate merger."""

import pytest

from app.routing.candidate_fusion import rrf_score, fuse_candidates


def test_rrf_score_basic():
    """RRF score decreases as ranks increase."""
    s1 = rrf_score(1, 1)  # both rank 1
    s2 = rrf_score(5, 5)  # both rank 5
    s3 = rrf_score(10, 10)  # both rank 10
    assert s1 > s2 > s3


def test_fuse_candidates_dedup():
    """Fused list should contain each candidate once with a combined score."""
    dense = [("agent-A", 1), ("agent-B", 3)]
    lexical = [("agent-A", 2), ("agent-C", 1)]
    fused = fuse_candidates(dense, lexical)
    candidate_names = [name for name, _ in fused]
    assert "agent-A" in candidate_names
    assert "agent-B" in candidate_names
    assert "agent-C" in candidate_names
    # agent-A appears once in the output (deduplicated)
    assert candidate_names.count("agent-A") == 1

