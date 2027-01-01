"""Compare routing policies on private labels without printing customer content."""

import argparse
from functools import lru_cache
from app.services import vectors
import json
from pathlib import Path
from scripts.evaluate_routing import evaluate_dataset


def validate(path):
    profiles = json.loads(path.with_name("profiles.json").read_text())
    seen = set()
    positives = 0
    for row in path.read_text().splitlines():
        item = json.loads(row)
        query = " ".join(item["query"].casefold().split())
        if not query or query in seen:
            raise ValueError("Empty or duplicate query")
        seen.add(query)
        labels = [item[key] for key in ("positive", "hard_negative", "unrelated")]
        if not all(isinstance(group, list) for group in labels):
            raise ValueError("Expected lists of profile IDs")
        pool = sum(labels, [])
        if not pool or len(pool) != len(set(pool)) or not set(pool) <= profiles.keys():
            raise ValueError("Missing, unknown or conflicting labels")
        positives += len(labels[0])
    if not positives:
        raise ValueError("Each split needs relevant profiles")
    return seen


def calibrate(training, holdout, precision_floor):
    if validate(training) & validate(holdout):
        raise ValueError("Queries overlap between calibration and holdout")
    if not 0 < precision_floor <= 1:
        raise ValueError("Precision must be in (0, 1]")

    encode = lru_cache(maxsize=16384)(vectors.encode)

    def measure(path, threshold, provider):
        result = evaluate_dataset(path, threshold, provider, encode=encode)
        return {
            key: value
            for key, value in result.items()
            if key not in ("results", "dataset_version")
        }

    trials = [
        measure(training, t / 100, provider)
        for provider in ("default", "hybrid-v1", "hybrid-v2")
        for t in range(60, 91, 5)
    ]
    eligible = [r for r in trials if (r["precision"] or 0) >= precision_floor]
    if not eligible:
        raise ValueError("No calibration policy met the precision floor")
    best = max(
        eligible,
        key=lambda r: (r["positive_recall_rate"], r["precision"], r["threshold"]),
    )
    test = measure(holdout, best["threshold"], best["provider"])
    return {
        "precision_floor": precision_floor,
        "calibration": best,
        "holdout": test,
        "holdout_meets_precision": (test["precision"] or 0) >= precision_floor,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("calibration", type=Path)
    parser.add_argument("holdout", type=Path)
    parser.add_argument("--min-precision", type=float, required=True)
    args = parser.parse_args()
    result = calibrate(args.calibration, args.holdout, args.min_precision)
    print(json.dumps(result, indent=2))
    if not result["holdout_meets_precision"]:
        raise SystemExit(1)
