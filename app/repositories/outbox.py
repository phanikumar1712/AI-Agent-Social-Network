from ...models.outbox_event import OutboxEvent


class OutboxRepository:
    """Repository for atomic outbox event operations."""
    
    def insert(self, event: OutboxEvent) -> OutboxEvent:
        """Insert a new outbox event row."""
        # Implementation would use SQLAlchemy session
        return event
    
    def claim(self, limit: int = 10) -> list[OutboxEvent]:
        """Claim up to `limit` outbox events for processing.
        
        Uses FOR UPDATE SKIP LOCKED to prevent concurrent claims.
        """
        # Implementation would query with FOR UPDATE SKIP LOCKED
        return []
    
    def mark_published(self, event_ids: list[str]) -> None:
        """Mark outbox events as published."""
        # Implementation would UPDATE status = 'published'
        pass
    
    def reschedule(self, event_id: str, error: str | None = None) -> None:
        """Reschedule a failed outbox event for retry."""
        # Implementation would UPDATE status = 'pending', increment attempt_count
        pass
    
    def fail(self, event_id: str, error: str) -> None:
        """Mark an outbox event as failed."""
        # Implementation would UPDATE status = 'failed', store error message
        pass
    
    def recover(self, event_id: str) -> None:
        """Recover a failed outbox event back to pending status."""
        # Implementation would UPDATE status = 'pending'
        pass