"""Script to evaluate retrieval performance."""

import json
from pathlib import Path
from typing import Any


def evaluate_dataset(dataset_path: Path) -> dict[str, Any]:
    """Evaluate a retrieval dataset and return summary metrics."""
    with open(dataset_path) as f:
        data = json.load(f) if dataset_path.suffix == ".json" else []
        if isinstance(data, str):
            data = [line.strip() for line in data if line.strip()]
            data = [json.loads(line) for line in data if line.strip()]
    
    if not data:
        return {"error": "empty dataset"}
    
    # Count by label
    label_counts: dict[str, int] = {}
    for item in data:
        label = item.get("label", "unknown")
        label_counts[label] = label_counts.get(label, 0) + 1
    
    # Count by category
    category_counts: dict[str, int] = {}
    for item in data:
        cat = item.get("category", "unknown")
        category_counts[cat] = category_counts.get(cat, 0) + 1
    
    return {
        "total_items": len(data),
        "label_distribution": label_counts,
        "category_distribution": category_counts,
    }


def main() -> None:
    """Run evaluation on seed cases dataset."""
    dataset_path = Path("tests/routing_eval/datasets/seed_cases.jsonl")
    
    if not dataset_path.exists():
        print(f"Dataset not found: {dataset_path}")
        return
    
    result = evaluate_dataset(dataset_path)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()