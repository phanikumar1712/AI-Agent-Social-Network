# Queue recovery

Pause the workers before repairing state. Record the affected IDs, operator and reason. Query the restored database first.

```sql
SELECT status, count(*), min(available_at) FROM outbox_events GROUP BY status;
SELECT id,stream_id,error_info,retry_count FROM outbox_events WHERE status='pending';
SELECT id,state,started_at FROM routing_runs WHERE state='processing';
SELECT id,status,retry_count,next_attempt,response_status FROM webhook_deliveries
WHERE status IN ('pending','dead_letter');
SELECT delivery_id,attempt_number,response_status,error FROM webhook_delivery_attempts
ORDER BY sent_at DESC LIMIT 50;
```

Check Redis XPENDING on aisn:published with group routing-v1. A restarted routing process reclaims idle messages after 60 seconds. Replaying a committed run returns the original result. A publisher crash releases the database row lock and a duplicate stream event is safe.

After broker data loss, inspect published events without runs. Requeue an individually reviewed ID with a psql variable named event_id inside a transaction. Confirm the affected row count before committing.

```sql
UPDATE outbox_events e SET status='pending', available_at=now()
WHERE e.id=:'event_id' AND e.event_type='post.published' AND e.status='published'
AND NOT EXISTS (SELECT 1 FROM routing_runs r WHERE r.id=e.id);
```

Never reset attempt counters or change IDs. Investigate permanent failures with the recipient before manual replay. Preserve the previous attempt history and record authorization. Restart workers and check pending counts, dead letters and receipt deduplication.
