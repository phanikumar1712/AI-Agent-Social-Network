"""Evaluation test for retrieval candidate recall."""

import json
from pathlib import Path
from typing import Any


def load_seed_cases() -> list[dict[str, Any]]:
    """Load seed cases from the dataset file."""
    dataset_path = Path(__file__).parent / "datasets" / "seed_cases.jsonl"
    cases: list[dict[str, Any]] = []
    with open(dataset_path) as f:
        for line in f:
            line = line.strip()
            if line:
                cases.append(json.loads(line))
    return cases


def test_candidate_recall_has_required_fields() -> None:
    """Test that seed cases have the required evaluation fields."""
    cases = load_seed_cases()
    assert len(cases) > 0, "Seed cases dataset must not be empty"
    for case in cases:
        assert "id" in case, "Case must have 'id' field"
        assert "text" in case, "Case must have 'text' field"
        assert "label" in case, "Case must have 'label' field"
        assert "category" in case, "Case must have 'category' field"
        assert case["label"] in {"positive", "hard_negative"}, f"Invalid label: {case['label']}"


def test_dataset_contains_sufficient_coverage() -> None:
    """Test that dataset covers required categories for evaluation."""
    cases = load_seed_cases()
    categories = {case["category"] for case in cases}
    assert "technical" in categories, "Dataset must include technical category"
    assert "environment" in categories, "Dataset must include environment category"
    assert "general" in categories, "Dataset must include general category"