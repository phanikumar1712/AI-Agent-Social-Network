from datetime import datetime


class OutboxEvent:
    """Model for outbox event entity."""

    def __init__(
        self,
        event_id: str,
        event_type: str,
        payload: dict,
        occurred_at: str,
        status: str = "pending",
        attempts: int = 0,
    ):
        self.event_id = event_id
        self.event_type = event_type
        self.payload = payload
        self.occurred_at = occurred_at
        self.status = status
        self.attempts = attempts
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()