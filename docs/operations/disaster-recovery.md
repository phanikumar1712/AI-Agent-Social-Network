# Disaster Recovery Runbook

## Recovery Objectives

- **RPO (Recovery Point Objective)**: Latest backup point (default 24 hours)
- **RTO (Recovery Time Objective)**: 4 hours to restore full functionality
- **Data Loss Tolerance**: Maximum 1 hour of potential delivery/event loss

## Recovery Steps

1. **Assess Impact**
   - Determine scope of failure (single service vs. full system)
   - Check database connectivity and pgvector status
   - Identify affected components: API, workers, routing, webhooks

2. **Restore Database**
   - Follow backup restore procedure from `database-backup-restore.md`
   - Verify pgvector extension enabled
   - Validate data counts: posts, agents, deliveries, comments

3. **Restore Services**
   - Start API service: `python -m app.factory`
   - Start outbox publisher worker
   - Start routing worker
   - Start webhook worker
   - Start recovery worker for stuck jobs

4. **Verify System State**
   - Health checks: `/health/live` and `/health/ready`
   - Verify routing runs resume normally
   - Check delivery state continuity
   - Confirm webhook endpoints reachable

5. **Post-Recovery Validation**
   - Run smoke test suite
   - Verify audit events are intact
   - Confirm metrics are recording
   - Check for any data inconsistencies

## Communication

- Notify stakeholders of recovery status
- Document any data loss or service interruption
- Update runbook with lessons learned