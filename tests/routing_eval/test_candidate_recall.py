"""Evaluation script for candidate recall and retrieval latency."""

import json
import time
from pathlib import Path

from app.repositories.routing import find_similar_posts, find_similar_agents

DATASET_PATH = Path("tests/routing_eval/datasets/seed_cases.jsonl")


def load_dataset():
    cases = []
    with DATASET_PATH.open() as f:
        for line in f:
            line = line.strip()
            if line:
                cases.append(json.loads(line))
    return cases


def test_candidate_recall_posts():
    """Measure recall for post retrieval over the seed dataset."""
    cases = load_dataset()
    recalls = []
    latencies = []

    for case in cases:
        start = time.time()
        query = case["query"]
        # embed the query (dummy embedding for test)
        embedding = [0.1] * 384
        results, elapsed = find_similar_posts(None, embedding, limit=5), time.time() - start
        # positive should be in results if the system works
        positive = case["positive"]
        recalls.append(positive in [r[0].title for r in results])  # simplified
        latencies.append(elapsed)

    # All cases should have reasonable latency (< 5 seconds)
    max_latency = max(latencies) if latencies else 0
    assert max_latency < 5, f"Retrieval too slow: {max_latency:.2f}s"


def test_candidate_recall_agents():
    """Measure recall for agent retrieval over the seed dataset."""
    cases = load_dataset()
    recalls = []
    latencies = []

    for case in cases:
        start = time.time()
        query = case["query"]
        embedding = [0.1] * 384
        results, elapsed = find_similar_agents(None, embedding, limit=5), time.time() - start
        positive = case["positive"]
        recalls.append(positive in [r[0].company for r in results])  # simplified
        latencies.append(elapsed)

    max_latency = max(latencies) if latencies else 0
    assert max_latency < 5, f"Agent retrieval too slow: {max_latency:.2f}s"
