# Local workload measurements

31 December 2026. One sequential process, PostgreSQL 16 with pgvector, Redis 7, CPU MiniLM. Run the load case with the test services described in the README.

| Path | Samples | Operations per second | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|---:|---:|
| Publication, embedding, Redis and routing | 30 | 15.20 | 63.44 | 82.88 | 136.58 |
| Signed dispatch and result persistence | 90 | 54.27 | 16.51 | 29.26 | 31.71 |

The 50 profiles produced 60 queued deliveries across 30 posts. An in-process transport verified every signature and returned 503 for one recipient's first attempts. The other 30 completed before forcing retries. All 60 completed after retries and zero remained. Dispatch timings exclude the backoff delay and external network latency. This measures a small local workload. It cannot establish production throughput or large-index recall.

## Quality

The three non-demo seed queries have four positives, three hard negatives and three unrelated profiles. Cross-industry candidates lack relevance labels and are excluded. At the PRD threshold of 0.75, no candidate passed. Recall was zero and precision was undefined (the JSON uses zero for empty selections). At 0.65, three of four positives passed, with no false positives. Treat this as exploratory. Gather independently labeled business cases before changing the default. The same model matched the longer demo offer at approximately 0.83.

## Optional hybrid ranking experiment · 1 January 2027

I compared a fixed shortlist of up to 10 candidates and a cap of 5 recipients using the pinned MiniLM model. The business examples are synthetic. Each of the 14 queries has labels for all 12 profiles, including two queries with no relevant recipients. These cases test plausible mistakes such as confusing food packaging with waste collection. They are regression tests and provide no estimate of partner traffic quality.

| Dataset | Provider | Threshold | Relevant matches | False positives | Recall |
|---|---|---:|---:|---:|---:|
| Seed | default | 0.75 | 0/4 | 0 | 0% |
| Seed | default | 0.65 | 3/4 | 0 | 75% |
| Seed | hybrid-v1 | 0.75 | 3/4 | 0 | 75% |
| Business | default | 0.75 | 9/12 | 0 | 75% |
| Business | default | 0.65 | 11/12 | 1 | 91.7% |
| Business | hybrid-v1 | 0.75 | 9/12 | 0 | 75% |

The seed cases guided the hybrid design. The business set showed no improvement over the default at 0.75. Both missed fraud detection, food waste collection and app localization. Lowering the cosine threshold to 0.65 also selected a packaging supplier for a composting request. Keep hybrid ranking opt-in until independently labeled partner data supports a change.

Hybrid v1 counts distinct case-insensitive words shared between the complete post and the interest manifest. Coverage is the fraction of distinct post words found in the manifest. For at least two shared words and cosine similarity of at least 0.55, the final score is `cosine + 0.30 × coverage² × (1 − cosine)`. Other scores remain unchanged. This heuristic can reward generic or negated phrases. It cannot recover profiles outside the vector shortlist. Explicit recipient thresholds still apply to raw cosine. The global threshold and recipient cap apply after reranking.

The evaluator now reports JSON null for undefined precision. Archived reports above used zero.

## Margin experiment and paired local measurements

Hybrid v2 starts with v1 word coverage. With at least two candidates, it compares the highest raw cosine to the best competing hybrid score. A cosine of at least 0.60 and a lead of at least 0.20 earn a bonus of 30% of the lead, capped at 0.12. The final score cannot exceed 1. Recipient cosine floors still apply.

At 0.75, v2 matched 3/4 seed positives and 11/12 business positives with zero false selections. It recovered fraud detection and app localization. The composting query still produced no selection. These examples guided the heuristic. The results are development measurements, and the bonus could select an irrelevant winner in a sparse pool. Validate on independently labeled requests before enabling it broadly.

Three alternating pairs of local workload runs compared commit 46c4bc7 to the optimized database paths. Each run used the default cosine policy, 50 profiles, 30 posts, 90 signed dispatch attempts and 30 injected 503s. All 60 deliveries completed per run. Each cell is the median of three run statistics.

| Path | Operations/s before | Operations/s after | p50 ms before → after | p95 ms before → after |
|---|---:|---:|---:|---:|
| Publication through routing | 31.41 | 37.05 | 29.94 → 25.51 | 39.42 → 31.09 |
| Signed dispatch | 136.26 | 173.40 | 6.82 → 5.44 | 11.16 → 8.22 |

Run `python -m pytest -qs tests/e2e/test_workflow.py::test_load` with the README test services. Optimized routing p95 ranged from 28.59 to 51.15 ms. This small sequential benchmark calls the business functions directly and excludes API middleware, worker telemetry, external transport and production concurrency.

## Concurrent local pipeline

The 1 January 2027 [rehearsal workload](../../docs/operations/rehearsal.md) completed 1,000 posts with eight threads and 1,000 profiles using the default ranking policy. Throughput was 47.63 loops/s with p50 158.94 ms, p95 247.44 ms and p99 326.49 ms. It recorded 1,000 completed routing runs, 2,000 queued deliveries and zero unacknowledged stream messages. This single run used repeated posts and synthetic profiles. It excludes API, external callback and sustained production load.
