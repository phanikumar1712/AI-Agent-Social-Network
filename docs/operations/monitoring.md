# Monitoring the API and workers

The API serves Prometheus text at `GET /metrics`. A separate bearer token is required. Missing configuration disables access. Fresh runs of `python scripts/local_settings.py` generate METRICS_TOKEN. For an existing .env.compose, add a new random METRICS_TOKEN using a secret manager and recreate the API and workers with the updated image. Preserve all other secrets. Store the same token in a private file readable by Prometheus. Keep the scrape on loopback or use TLS across hosts.

For a Prometheus process on the API host, adapt the following configuration. Copy [the rules](../../monitoring/alerts.yml) to the mounted rule path and configure Alertmanager separately.

```yaml
rule_files:
  - /etc/prometheus/aisn-alerts.yml
scrape_configs:
  - job_name: aisn
    scrape_interval: 15s
    authorization:
      credentials_file: /run/secrets/aisn_metrics
    static_configs:
      - targets: ['127.0.0.1:8000']
```

Check `up{job="aisn"}` first, then `aisn_metrics_source_up`. Scrapes retain available sources if one fails. HTTP histograms measure time to response headers by route template and status in each API process. Inspect p95 over five minutes with the following expression.

```promql
histogram_quantile(0.95, sum by (le,route) (rate(aisn_http_request_seconds_bucket[5m])))
```

Worker signals are shared per Redis stream and role. A role is up when at least one instance completed a loop within 30 seconds. Idle workers refresh approximately every 10 seconds. A stopped worker can remain visible for 30 seconds. Jobs count nonempty loops including retries and replay. Errors count exceptions escaping the loop body. Inspect delivery states for handled HTTP failures. Redis resets can reset counters. Scraping multiple APIs duplicates shared gauges, so use max across replicas for queue depths.

Queue depth includes scheduled retries. Overdue age starts at the scheduled attempt time. Stream lag is unknown before Redis reports a consumer group estimate. Investigate sustained lag, unacknowledged messages or dead letters using the [queue recovery guide](queue-recovery.md). The supplied alert durations and limits are starting points for staging. Tune them against normal traffic before paging.
