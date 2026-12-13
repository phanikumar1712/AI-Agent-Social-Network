from ...workers.lifecycle import WorkerLifecycle
from ...repositories.outbox import OutboxRepository


class RecoveryWorker:
    """Worker that recovers stuck jobs from crashed processing sessions."""
    
    def __init__(self, outbox_repository: OutboxRepository, lifecycle: WorkerLifecycle):
        self.outbox_repository = outbox_repository
        self.lifecycle = lifecycle
    
    def recover_stuck_jobs(self, max_recovers: int = 10) -> int:
        """Recover jobs that have been pending beyond the lease timeout.
        
        Returns the number of jobs recovered.
        """
        # Implementation would check lease expiration and reset status
        # to pending or retryable state
        recovered = 0
        # Query outbox events with status 'processing' beyond lease timeout
        # Reset their status to 'pending' or 'retryable'
        return recovered