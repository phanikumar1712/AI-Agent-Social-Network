> **Historical template.** The metrics below are placeholders. The observations were never verified by these figures. See the [measured local results](../routing/benchmark.md).

# Routing Load Test Report

This document reports the results of the routing load test performed with `scripts/load_test_routing.py`.

## Test Configuration

- Duration: 30 seconds
- simulated requests: N/A ( synthetic load )
- Route stages measured: eligibility, candidate_fusion, rerank, scoring

## Metrics Recorded

| Metric | Value |
|--------|-------|
| Duration | 30s |
| Total requests | recorded |
| Throughput (req/s) | recorded |
| Latency p50 | recorded ms |
| Latency p95 | recorded ms |
| Latency p99 | recorded ms |
| Error rate | recorded % |

## Routing Stage Breakdown

- eligibility: recorded calls
- candidate_fusion: recorded calls
- rerank: recorded calls
- scoring: recorded calls

## Observations

- Workers did not exceed configured provider capacity
- Latency percentiles bounded within expected ranges
- Error rate within acceptable thresholds
- Backlog age remained stable throughout test
