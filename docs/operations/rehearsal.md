# Release rehearsal

Run on a dedicated test host or a new Compose project. This overlay is scoped to the bundled PostgreSQL and Redis services. It does not configure a public ingress, cloud account, off-host storage or a notification recipient.

## Start and validate

Use the README prerequisites plus OpenSSL for the local HTTPS test. Run from the repository root. Existing deployments must preserve their encryption key and credentials. The commands below generate a fresh file for an isolated project. The API, Prometheus and Alertmanager ports bind to loopback.

```bash
python -c "from scripts.local_settings import generate; generate('.env.rehearsal')"
export AISN_IMAGE=aisn:rehearsal API_PORT=18000 PROMETHEUS_PORT=19090 ALERTMANAGER_PORT=19093
docker build -t "$AISN_IMAGE" .
rehearsal() {
  docker compose -p aisnrehearsal --env-file .env.rehearsal -f docker-compose.yml -f compose.operations.yml "$@"
}
rehearsal up -d --no-build --wait
SMOKE_BROWSER=1 SMOKE_URL=http://127.0.0.1:18000 python scripts/smoke_test.py
rehearsal exec -T prometheus promtool check rules /etc/prometheus/aisn-alerts.yml
rehearsal exec -T alertmanager amtool check-config /etc/alertmanager/alertmanager.yml
python -m pytest -q tests/security
```

The startup job provisions aisn_runtime after migrations. The API and workers use the restricted role on a read-only root filesystem with Linux capabilities dropped. Migrations, role provisioning and backups use the bundled database administrator. Keep this stack isolated. Use a separate backup account and managed secret storage for production. The API rejects missing, short or repeated production secrets. Interactive docs are disabled in production mode. The OpenAPI schema remains available to smoke checks.

View the Prometheus targets and rules on port 19090. In a disposable rehearsal only, stop the webhook worker, wait for AISNWorkerStalled on port 19093 and restart the worker. Verify that the alert clears. The local-only receiver retains alerts in Alertmanager without sending messages. Add an approved receiver and test notification delivery before relying on paging. See [monitoring](monitoring.md).

## Restore the newest backup

The backup service takes a logical dump on startup and every hour after a successful run. It checks the archive catalog before pruning its own archives older than seven full days. Its health check fails when no successful backup is less than 75 minutes old. Inspect backup health separately from API metrics.

```bash
rehearsal exec -T backup sh /backup.sh
rehearsal exec -T backup sh -c 'sh -s "$(ls -t /backups/*.dump | head -1)"' <scripts/restore_drill.sh
rehearsal down
```

The drill creates and removes a temporary database on the isolated host. Compare counts against the source snapshot. The dump contains private data and the Docker volume shares the host failure domain. Protect the volume and separately retain the master key. Validate encrypted off-host copies, continuous WAL recovery and recovery time on another host before promotion. Stopping Compose retains volumes. Do not remove volumes containing needed backups.

## Private routing calibration

Keep both JSONL files and their sibling profiles.json outside the repository. Each query needs adjudicated positive, hard_negative and unrelated lists of profile IDs. Include difficult negatives and cases with no relevant recipient. Follow the business fixture format. Use an independently reviewed holdout split by time and campaign. The script rejects identical normalized queries across splits. Review near duplicates separately.

```bash
python -m scripts.calibrate_routing /private/calibration.jsonl /private/holdout.jsonl --min-precision 0.95
```

The example floor is illustrative. Choose the precision requirement before scoring. The script compares three providers at seven thresholds on calibration data, selects by recall then precision then threshold and evaluates that choice on the holdout. It emits aggregate results and exits unsuccessfully for a missed precision target. Check absolute sample sizes and recall before adoption. It never updates running settings. Exact shortlist evaluation excludes live eligibility rules and approximate index behavior.

## Workload and partner verification

Start the disposable test services and export the two test URLs in the README. Run the following from the project root.

```bash
LOAD_PROFILES=1000 LOAD_POSTS=1000 LOAD_WORKERS=8 python -m pytest -qs tests/e2e/test_workflow.py::test_concurrent_pipeline
python -m pytest -q tests/security/test_tls_delivery.py
```

The load case measures concurrent publication, outbox processing and routing. Each loop can consume another publisher's event. Reported latencies measure work per loop. Delivery is queued without sending partner requests. The TLS test substitutes local DNS resolution and a temporary trust root. It checks successful signature verification, tamper rejection and hostname verification. Follow the [receiver contract](../integrations/webhook-receiver.md) with an approved sandbox URL and dedicated test keys for external DNS, TLS, duplicate receipt, key rotation and replay checks. Keep the release gated on real partner evidence.
