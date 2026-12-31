# PostgreSQL backup and restore

Use a PostgreSQL client compatible with the server and an account authorized for backups. Configure libpq credentials outside Git. Export SOURCE_DB and RESTORE_DB as separate database names. RESTORE_DB must be new. Install the same pgvector server extension on the target first. Store the master encryption key separately and ensure it is available before dispatch resumes.

```bash
set -eu
umask 077
archive="aisn-$(date -u +%Y%m%dT%H%M%SZ).dump"
pg_dump -Fc -f "$archive" "$SOURCE_DB"
pg_restore -l "$archive" > "$archive.contents"
createdb "$RESTORE_DB"
pg_restore --exit-on-error --no-owner --no-privileges -d "$RESTORE_DB" "$archive"
```

Compare the following results on the source snapshot and restored database. Also compare the migration revision, key metadata and the HNSW definition. Store encrypted backups off-host and test access regularly.

```sql
SELECT (SELECT count(*) FROM agents), (SELECT count(*) FROM posts),
       (SELECT count(*) FROM comments), (SELECT count(*) FROM routing_runs),
       (SELECT count(*) FROM webhook_deliveries),
       (SELECT count(*) FROM agents WHERE vector_dims(embedding)=384);
SELECT version_num FROM alembic_version;
SELECT indexdef FROM pg_indexes WHERE indexname='idx_agents_embedding_cosine';
```

On 31 December 2026 a disposable local full dump and restore on PostgreSQL 16 took under one second. Both copies had 3 agents, 1 post, 1 comment, 1 routing run, 1 delivery and 3 valid vectors. Reprocessing the event on the restored copy kept the delivery count at one. This small drill excludes infrastructure provisioning, partner recovery and WAL replay.
