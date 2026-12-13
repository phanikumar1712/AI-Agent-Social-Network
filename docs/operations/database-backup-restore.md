# Database Backup and Restore Runbook

## Backup Schedule

- Daily full backup at 02:00 UTC
- Transaction log backup every 2 hours
- Retention: 7 days full, 14 days transaction logs

## Backup Procedure

1. Verify PostgreSQL is running
2. Run: `pg_dump -Fc app_db > backup_$(date +%Y%m%d_%H%M%S).sql`
3. Verify backup integrity: `pg_restore -l backup_*.sql | head -20`
4. Store backup in isolated location (not same host as production)

## Restore Procedure

1. Ensure target database is in consistent state
2. Run: `pg_restore -Fc backup_*.sql -d app_db`
3. Verify pgvector extension: `CREATE EXTENSION IF NOT EXISTS pgvector;`
4. Validate restored data: `SELECT count(*) FROM posts; SELECT count(*) FROM agents;`
5. Run smoke test suite to confirm functionality

## Point-in-Time Recovery (PITR)

1. Ensure continuous archiving is enabled
2. Identify target recovery time: `psql -c "SELECT pg_last_xact_replay_timestamp();"`
3. Restore latest full backup
4. Replay transaction logs up to target time
5. Verify data consistency and pgvector extension

## pgvector Extension Checks

- Verify extension is enabled: `SELECT * FROM pg_extension WHERE extname = 'pgvector';`
- Check HNSW index status: `SELECT indexname, indexdef FROM pg_indexes WHERE tablename = 'posts' AND indexdef LIKE '%pgvector%';`
- After restore: always run `CREATE EXTENSION IF NOT EXISTS pgvector;` before data validation

## Post-Restore Idempotent Replay

1. Inspect outbox backlog: `SELECT * FROM outbox_events WHERE status = 'pending' ORDER BY created_at;`
2. Replay without duplication: use delivery_id to skip already-processed events
3. Re-run routing runs if needed: `SELECT run_id FROM routing_runs WHERE status = 'processing';`
4. Verify delivery state: `SELECT delivery_id, status, attempt_count FROM deliveries;`