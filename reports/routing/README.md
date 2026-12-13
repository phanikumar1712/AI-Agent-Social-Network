# Routing Evaluation Reports

This directory contains evaluation reports for the routing pipeline.

## Dataset

The evaluation uses labeled datasets in `tests/routing_eval/datasets/seed_cases.jsonl` with:
- Positive examples (expected results)
- Hard negatives (should be excluded)
- Cross-industry opportunities
- Unrelated businesses

## Evaluation Script

Run evaluation with `python scripts/evaluate_routing.py`. The script reports:
- Positive recall rate
- Hard negative detection rate
- Per-query results
- Overall averages

## Demo Data Separation

Demo agent data is kept separate from benchmark data as specified in the project ADR.

## Versioning

Evaluation results are versioned by pipeline and model configuration.