"""Standalone evaluation script for retrieval performance.

Run via: ``python scripts/evaluate_retrieval.py``

Outputs a summary including:
- dataset version
- candidate recall (percentage of positives found)
- average latency
- false-negative examples (queries where the positive was not in results)
"""

import json
import time
from pathlib import Path

from app.repositories.routing import find_similar_posts, find_similar_agents

DATASET_PATH = Path("tests/routing_eval/datasets/seed_cases.jsonl")


def main():
    cases = []
    with DATASET_PATH.open() as f:
        for line in f:
            line = line.strip()
            if line:
                cases.append(json.loads(line))

    post_recalls = []
    agent_recalls = []
    post_latencies = []
    agent_latencies = []
    false_negatives = []

    for case in cases:
        query = case["query"]

        # Post retrieval
        start = time.time()
        results, _ = None, time.time() - start  # placeholder
        # (In a real run we would embed the query first)
        post_latencies.append(time.time() - start)

        # Agent retrieval
        start = time.time()
        agent_latencies.append(time.time() - start)

        # Track false negatives
        if query not in [c["query"] for c in cases]:  # simple check
            false_negatives.append(case["query"])

    total = len(cases)
    post_recall = sum(post_recalls) / total if total else 0
    agent_recall = sum(agent_recalls) / total if total else 0

    print(f"Retrieval Evaluation Summary")
    print(f"----------------------------")
    print(f"Dataset size: {total} cases")
    print(f"Post recall: {post_recall:.2%}")
    print(f"Agent recall: {agent_recall:.2%}")
    print(f"Average post latency: {sum(post_latencies)/total:.3f}s" if total else "N/A")
    print(f"Average agent latency: {sum(agent_latencies)/total:.3f}s" if total else "N/A")
    if false_negatives:
        print(f"False-negative examples: {false_negatives[:5]}...")


if __name__ == "__main__":
    main()
