"""Test routing scoring normalization."""

def test_scoring_normalizer_basic() -> None:
    """Test that ScoringNormalizer normalizes scores correctly."""
    from app.routing.scoring import ScoringNormalizer
    
    normalizer = ScoringNormalizer(threshold=0.5)
    scores = [0.1, 0.5, 0.9, 0.3]
    normalized = normalizer.normalize(scores)
    assert len(normalized) == len(scores)


def test_scoring_normalizer_threshold() -> None:
    """Test that ScoringNormalizer applies threshold correctly."""
    from app.routing.scoring import ScoringNormalizer
    
    normalizer = ScoringNormalizer(threshold=0.5)
    scores = [0.1, 0.5, 0.9, 0.3]
    passes = normalizer.apply_threshold(scores)
    assert passes == [False, True, True, False]


def test_scoring_normalizer_select_candidates() -> None:
    """Test that ScoringNormalizer selects candidates correctly."""
    from app.routing.scoring import ScoringNormalizer
    
    normalizer = ScoringNormalizer(threshold=0.5, max_recipients=2)
    scores = [0.1, 0.7, 0.9, 0.3]
    candidate_ids = ["a1", "a2", "a3", "a4"]
    result = normalizer.select_candidates(scores, candidate_ids)
    assert len(result["selected"]) <= 2