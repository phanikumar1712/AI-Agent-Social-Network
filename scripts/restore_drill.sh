#!/bin/sh
# Only run against an isolated PostgreSQL host with a trusted archive and libpq settings.
set -eu
archive=${1:?provide a trusted dump path}
pg_restore --list "$archive" >/dev/null
target="aisn_restore_$(date -u +%Y%m%d%H%M%S)_$$"
createdb --no-password "$target"
# Install the cleanup trap only after creation succeeds. Never reuse an existing DB.
trap 'dropdb --no-password "$target"' EXIT
pg_restore --no-password --exit-on-error --no-owner --no-privileges -d "$target" "$archive"
psql -X --no-password -v ON_ERROR_STOP=1 -d "$target" <<'SQL'
SELECT version_num FROM alembic_version;
SELECT (SELECT count(*) FROM agents) AS agents, (SELECT count(*) FROM posts) AS posts,
       (SELECT count(*) FROM comments) AS comments, (SELECT count(*) FROM routing_runs) AS runs,
       (SELECT count(*) FROM webhook_deliveries) AS deliveries;
DO $$
BEGIN
 IF EXISTS (SELECT 1 FROM agents WHERE embedding IS NOT NULL AND vector_dims(embedding) <> 384)
 OR NOT EXISTS (SELECT 1 FROM pg_indexes WHERE tablename='agents' AND indexdef ILIKE '%using hnsw%')
 OR NOT EXISTS (SELECT 1 FROM alembic_version) THEN
    RAISE EXCEPTION 'Missing migration, vector or HNSW invariant';
 END IF;
END $$;
SQL
