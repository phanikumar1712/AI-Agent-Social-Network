# Routing evaluation

Run `python -m scripts.evaluate_routing` after installing the project and downloading the verified model. The evaluator compares each query against its labeled positives, hard negatives and unrelated profiles in tests/routing_eval/datasets. The demo companies are separate.

[Default results](minilm-seed.json) use the product threshold of 0.75. [Exploratory results](minilm-exploratory.json) use SCORE_THRESHOLD=0.65. See [measurement notes](benchmark.md) for limitations.

Compare the same labeled business cases across settings with the following commands. Use `--dataset seed` to repeat the original examples.

```bash
python -m scripts.evaluate_routing --dataset business --provider default --threshold 0.75
python -m scripts.evaluate_routing --dataset business --provider default --threshold 0.65
python -m scripts.evaluate_routing --dataset business --provider hybrid-v1 --threshold 0.75
python -m scripts.evaluate_routing --dataset business --provider hybrid-v2 --threshold 0.75
```

The live test suite checks the hybrid results against the default using the real model. The evaluator applies the vector shortlist before reranking and records both missed positives and false selections through the per-query results and aggregate counts.
