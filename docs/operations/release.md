# Release verification

CI runs isolated service tests and starts the built image on an ephemeral runner. It never publishes an image, pushes a branch or deploys to staging. The operator controls promotion.

1. Review the branch diff and release commit. Run the complete README suite. Record the model digest, threshold and evaluation result. Confirm quality and load requirements with the product owner.
2. Take a database backup and prove restoration in isolation. Save the prior image digest, configuration, keys and migration revision.
3. In an authorized staging environment, apply migrations while writes are paused. Run the embedding backfill if required. Restart the API and workers. Set SMOKE_URL to the staging base URL and run `python scripts/smoke_test.py`. Verify worker logs and outbox age separately.
4. Before external rollout, validate DNS and TLS delivery against a controlled partner receiver, test secret rotation and confirm monitoring, retention and recovery objectives. Use an isolated test account for an authorized canary. Do not promote if requests error, backlog grows or selection quality fails.
5. On failure, pause writes and deliveries. Roll back to the previous image only when schema and model versions remain compatible. Otherwise restore to a separate database, verify state and reconcile downstream effects before switching. Preserve existing message and delivery IDs.
