# Queue Recovery and Dead-Letter Runbook

## Inspecting Outbox Backlog

1. View pending outbox events:
   ```sql
   SELECT event_id, event_type, created_at, status, attempts
   FROM outbox_events
   WHERE status = 'pending'
   ORDER BY created_at;
   ```

2. View stuck routing runs:
   ```sql
   SELECT run_id, started_at, status, candidate_count
   FROM routing_runs
   WHERE status = 'processing';
   ```

3. View dead-letter deliveries:
   ```sql
   SELECT delivery_id, status, attempt_count, last_attempt_at, error_message
   FROM deliveries
   WHERE outcome = 'dead_letter'
   ORDER BY last_attempt_at DESC;
   ```

## Stale Pending Messages

1. Identify messages pending > 24 hours:
   ```sql
   SELECT event_id, created_at, 
          EXTRACT(EPOCH FROM (NOW() - created_at)) / 3600 AS hours_pending
   FROM outbox_events
   WHERE status = 'pending'
   AND created_at < NOW() - INTERVAL '24 hours';
   ```

2. Resolve based on cause:
   - **Retry budget exhausted**: Move to dead-letter per policy
   - **Temporary failure**: Reschedule with exponential backoff
   - **Duplicate detection**: Skip if delivery_id already processed
   - **Missing dependencies**: Restart required services

## Safe Replay Steps

1. **Always preserve IDs**: Never rename or modify event_id, delivery_id, run_id
2. **Check for prior processing**: Query by delivery_id before replaying
3. **Use idempotent endpoints**: Replay through API with same payload
4. **Verify after replay**: Confirm status changed from pending/completed
5. **Monitor backlog**: Ensure count decreases after replay

## Circuit-Breaker State Recovery

1. Inspect current breaker states (if stored in DB or Redis)
2. Check cooldown timers before re-enabling
3. Reset only after manual review of failure pattern
4. Document reason for state change in audit log

## Dead-Letter Replay Policy

1. **Never replay without review**: Dead-letter indicates permanent failure
2. **Review failure reason**: Check error_message, HTTP status, response body
3. **Update if fix applied**: If root cause resolved, cautiously replay
4. **Update policy if needed**: Adjust retry thresholds or circuit-breaker limits
5. **Audit the replay**: Record in audit log with actor, action, and timestamp