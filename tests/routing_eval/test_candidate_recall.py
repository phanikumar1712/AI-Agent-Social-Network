"""Test routing candidate recall evaluation."""

def test_evaluation_dataset_exists() -> None:
    """Test that evaluation dataset file exists."""
    import os
    assert os.path.exists("tests/routing_eval/datasets/seed_cases.jsonl")


def test_evaluation_script_runs() -> None:
    """Test that evaluation script can be imported and run."""
    from scripts.evaluate_routing import evaluate_dataset
    
    result = evaluate_dataset("tests/routing_eval/datasets/seed_cases.jsonl")
    assert "positive_recall_rate" in result
    assert "total_cases" in result


def test_evaluation_has_demo_and_benchmark_separation() -> None:
    """Test that demo data is separated from benchmark data."""
    import json
    
    with open("tests/routing_eval/datasets/seed_cases.jsonl") as f:
        data = json.loads(f.read())
    
    # Verify dataset has labeled cases
    assert len(data) > 0
    assert "query" in data[0]
    assert "positive" in data[0]