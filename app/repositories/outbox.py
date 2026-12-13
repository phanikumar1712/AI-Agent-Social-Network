"""Outbox repository with atomic operations."""

from typing import Optional


class OutboxRepository:
    """Repository for atomic outbox operations."""

    def insert(self, event_id: str, event_type: str, payload: dict, occurred_at: str) -> None:
        """Insert a new outbox event atomically."""
        # Implementation would insert into database
        pass

    def claim(self, limit: int = 10) -> list[dict]:
        """Claim pending events for processing using FOR UPDATE SKIP LOCKED.
        
        Returns list of events that were claimed.
        """
        # Implementation would claim events with lock
        return []

    def mark_published(self, event_id: str) -> None:
        """Mark an event as published."""
        # Implementation would update event status
        pass

    def reschedule(self, event_id: str, new_attempts: int) -> None:
        """Reschedule a failed event for retry."""
        # Implementation would reschedule event
        pass

    def fail(self, event_id: str, error: str) -> None:
        """Mark an event as failed."""
        # Implementation would mark event as failed
        pass

    def recover(self, event_id: str) -> None:
        """Recover a stuck event from failed state."""
        # Implementation would recover event
        pass