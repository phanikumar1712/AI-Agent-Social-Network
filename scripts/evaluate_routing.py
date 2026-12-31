"""Evaluate real cosine selections against the labeled non-demo profiles."""

import json
from pathlib import Path
import numpy as np
from app.services import vectors
from app.routing.pipeline import rank
from app.models import Agent
from app.core.config import settings


def evaluate_dataset(dataset_path, threshold=None):
    path = Path(dataset_path)
    profiles = json.loads(path.with_name("profiles.json").read_text())
    threshold = settings.score_threshold if threshold is None else threshold
    cases = []
    hits = total = returned = negatives = avoided = 0
    for line in path.read_text().splitlines():
        case = json.loads(line)
        query = vectors.encode(case["query"])
        labels = set(case["positive"])
        hard = set(case["hard_negative"])
        pool = labels | hard | set(case["unrelated"])
        pairs = []
        for name in sorted(pool):
            vector = vectors.encode(profiles[name])
            distance = 1 - float(
                query @ vector / (np.linalg.norm(query) * np.linalg.norm(vector))
            )
            pairs.append((Agent(id=name), distance))
        decisions = list(rank(pairs, threshold, settings.max_recipients, {}))[
            : settings.top_k
        ]
        selected = {a.id for a, s, d in decisions if d == "selected"}
        hits += len(labels & selected)
        total += len(labels)
        returned += len(selected)
        negatives += len(hard)
        avoided += len(hard - selected)
        cases.append(
            {
                "query": case["query"],
                "selected": sorted(selected),
                "scores": {a.id: round(score, 6) for a, score, _ in decisions},
                "near_threshold": [
                    a.id for a, score, _ in decisions if abs(score - threshold) <= 0.05
                ],
            }
        )
    return {
        "dataset_version": "seed-v2",
        "model": vectors.MODEL,
        "total_cases": len(cases),
        "threshold": threshold,
        "precision": hits / returned if returned else 0,
        "positive_recall_rate": hits / total,
        "hard_negative_detection_rate": avoided / negatives,
        "results": cases,
    }


if __name__ == "__main__":
    print(
        json.dumps(
            evaluate_dataset("tests/routing_eval/datasets/seed_cases.jsonl"), indent=2
        )
    )
