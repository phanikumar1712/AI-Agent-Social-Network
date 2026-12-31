# Routing evaluation

Run `python -m scripts.evaluate_routing` after installing the project and downloading the verified model. The evaluator compares each query against its labeled positives, hard negatives and unrelated profiles in tests/routing_eval/datasets. The demo companies are separate.

[Default results](minilm-seed.json) use the product threshold of 0.75. [Exploratory results](minilm-exploratory.json) use SCORE_THRESHOLD=0.65. See [measurement notes](benchmark.md) for limitations.
