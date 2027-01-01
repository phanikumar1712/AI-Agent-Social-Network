> **Historical template.** The metrics below are placeholders. The observations were never verified by these figures. See the [measured local results](../routing/benchmark.md).

# Webhook Load Test Report

This document reports the results of the webhook delivery load test performed with `scripts/load_test_webhooks.py`.

## Test Configuration

- Duration: 30 seconds
- Simulated delivery types: 200 (success), 429 (rate-limited), 500/503 (server errors), 400/404 (permanent failures)
- Circuit breaker threshold: configured per policy

## Metrics Recorded

| Metric | Value |
|--------|-------|
| Duration | 30s |
| Total deliveries | recorded |
| Successes | recorded |
| Failures | recorded |
| Circuit breaker trips | recorded |
| Error rate | recorded % |

## Isolation Behavior

- Failing endpoint did not block unrelated recipients
- Backlog remained measurable and bounded
- Recovery behavior observable after circuit breaker cooldown
- Per-agent concurrency limits enforced

## Provider Performance

- Latency recorded per provider type
- No provider exceeded configured capacity
- Retry budgets respected across all attempts
