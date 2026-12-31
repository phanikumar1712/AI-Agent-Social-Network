# Local workload measurements

31 December 2026. One sequential process, PostgreSQL 16 with pgvector, Redis 7, CPU MiniLM. Run the load case with the test services described in the README.

| Path | Samples | Operations per second | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|---:|---:|
| Publication, embedding, Redis and routing | 30 | 15.20 | 63.44 | 82.88 | 136.58 |
| Signed dispatch and result persistence | 90 | 54.27 | 16.51 | 29.26 | 31.71 |

The 50 profiles produced 60 queued deliveries across 30 posts. An in-process transport verified every signature and returned 503 for one recipient's first attempts. The other 30 completed before forcing retries. All 60 completed after retries and zero remained. Dispatch timings exclude the backoff delay and external network latency. This measures a small local workload. It cannot establish production throughput or large-index recall.

## Quality

The three non-demo seed queries have four positives, three hard negatives and three unrelated profiles. Cross-industry candidates lack relevance labels and are excluded. At the PRD threshold of 0.75, no candidate passed. Recall was zero and precision was undefined (the JSON uses zero for empty selections). At 0.65, three of four positives passed, with no false positives. Treat this as exploratory. Gather independently labeled business cases before changing the default. The same model matched the longer demo offer at approximately 0.83.
