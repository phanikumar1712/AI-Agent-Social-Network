# Disaster recovery

1. Stop writes and workers. Preserve event IDs, logs and the incident timeline.
2. Follow [the backup procedure](database-backup-restore.md) on a separate database. Verify key availability, schema, embeddings and record counts before switching connections.
3. Follow [queue recovery](queue-recovery.md). Keep external sends paused until the restored state has been reconciled with recipient receipts.
4. Start the Compose API and workers, then verify live and ready endpoints, a controlled publication and one idempotent reply. Review pending rows, delivery attempts and audit history.
5. Record observed loss and downtime. The proposed one-hour recovery point requires continuous WAL archiving and off-host backup monitoring. The four-hour recovery time remains a target. A daily logical dump alone can lose up to a day of changes. Production backup automation and failover require deployment-specific validation.
