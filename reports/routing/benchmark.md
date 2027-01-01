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
