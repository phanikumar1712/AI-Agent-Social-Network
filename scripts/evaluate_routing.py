"""Evaluate real cosine selections against the labeled non-demo profiles."""

import argparse
import json
from pathlib import Path
import numpy as np
from app.services import vectors
from app.routing.pipeline import decide
from app.models import Agent
from app.core.config import settings


def evaluate_dataset(dataset_path, threshold=None, provider=None, *, encode=None):
    encode = encode or vectors.encode
    path = Path(dataset_path)
    profiles = json.loads(path.with_name("profiles.json").read_text())
    threshold = settings.score_threshold if threshold is None else threshold
    provider = settings.reranker_provider if provider is None else provider
    embeddings = {}
    cases = []
    hits = total = returned = negatives = avoided = 0
    for line in path.read_text().splitlines():
        case = json.loads(line)
        query = encode(case["query"])
        labels = set(case["positive"])
        hard = set(case["hard_negative"])
        pool = labels | hard | set(case["unrelated"])
        pairs = []
        for name in sorted(pool):
            if name not in embeddings:
                embeddings[name] = encode(profiles[name])
            vector = embeddings[name]
            distance = 1 - float(
                query @ vector / (np.linalg.norm(query) * np.linalg.norm(vector))
            )
            pairs.append((Agent(id=name, interest_manifest=profiles[name]), distance))
        shortlist = sorted(pairs, key=lambda pair: pair[1])[: settings.top_k]
        decisions = list(
            decide(
                shortlist,
                threshold,
                settings.max_recipients,
                {},
                case["query"],
                provider,
            )
        )
        selected = {item.agent.id for item in decisions if item.state == "selected"}
        hits += len(labels & selected)
        total += len(labels)
        returned += len(selected)
        negatives += len(hard)
        avoided += len(hard - selected)
        cases.append(
            {
                "query": case["query"],
                "selected": sorted(selected),
                "scores": {item.agent.id: round(item.score, 6) for item in decisions},
                "near_threshold": [
                    item.agent.id
                    for item in decisions
                    if abs(item.score - threshold) <= 0.05
                ],
            }
        )
    return {
        "dataset_version": "business-v1"
        if path.parent.name == "business"
        else "seed-v2",
        "provider": provider,
        "hits": hits,
        "positives": total,
        "false_positives": returned - hits,
        "top_k": settings.top_k,
        "recipient_cap": settings.max_recipients,
        "model": vectors.MODEL,
        "total_cases": len(cases),
        "threshold": threshold,
        "precision": hits / returned if returned else None,
        "positive_recall_rate": hits / total if total else None,
        "hard_negative_detection_rate": avoided / negatives if negatives else None,
        "results": cases,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", choices=["seed", "business"], default="seed")
    parser.add_argument("--provider", choices=["default", "hybrid-v1", "hybrid-v2"])
    parser.add_argument("--threshold", type=float)
    args = parser.parse_args()
    filename = (
        "business/cases.jsonl" if args.dataset == "business" else "seed_cases.jsonl"
    )
    report = evaluate_dataset(
        Path("tests/routing_eval/datasets") / filename, args.threshold, args.provider
    )
    print(json.dumps(report, indent=2))
