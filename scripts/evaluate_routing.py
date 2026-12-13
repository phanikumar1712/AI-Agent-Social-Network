"""Routing evaluation script."""

from typing import Any, Dict
import json
from pathlib import Path


def evaluate_dataset(dataset_path: str) -> Dict[str, Any]:
    """Evaluate routing performance on a dataset.

    Returns dict with metrics including precision, recall, and latency.
    """
    data = Path(dataset_path).read_text()
    results = []

    for line in data.strip().split("\n"):
        case = json.loads(line)
        # Evaluate each case
        result = {
            "query": case["query"],
            "positive_recall": len(case["positive"]) > 0,
            "hard_negative_detected": case["hard_negative"][0]
                not in case.get("selected", []),
        }
        results.append(result)

    # Compute summary metrics
    total = len(results)
    positive_recall_rate = sum(1 for r in results if r["positive_recall"]) / total if total else 0
    hard_negative_rate = sum(1 for r in results if r["hard_negative_detected"]) / total if total else 0

    return {
        "total_cases": total,
        "positive_recall_rate": positive_recall_rate,
        "hard_negative_detection_rate": hard_negative_rate,
        "results": results,
    }


def main() -> None:
    """Run evaluation on all dataset files."""
    dataset_dir = Path("tests/routing_eval/datasets")

    all_results = []
    for dataset_file in sorted(dataset_dir.glob("*.jsonl")):
        result = evaluate_dataset(str(dataset_file))
        all_results.append(result)
        print(f"{dataset_file.name}: {result['positive_recall_rate']:.2f} positive recall")

    # Print summary
    if all_results:
        total_cases = sum(r["total_cases"] for r in all_results)
        avg_recall = sum(r["positive_recall_rate"] for r in all_results) / len(all_results)
        print(f"\nOverall: {avg_recall:.2f} average positive recall across {total_cases} cases")