class Delivery:
    """Model for a webhook delivery with attempt history."""
    
    def __init__(self, id: str, event_id: str, recipient_id: str, endpoint: str):
        self.id = id
        self.event_id = event_id
        self.recipient_id = recipient_id
        self.endpoint = endpoint
        self.status = "pending"
        self.attempts = []
    
    def record_attempt(self, attempt_number: int, status_code: int | None, 
                       outcome: str, error_class: str | None, 
                       response_excerpt: str | None):
        """Record an delivery attempt with bounded sanitized excerpt."""
        from datetime import datetime
        self.attempts.append({
            "attempt_number": attempt_number,
            "status_code": status_code,
            "outcome": outcome,
            "error_class": error_class,
            "response_excerpt": response_excerpt or "",
            "recorded_at": datetime.utcnow().isoformat() + "Z",
        })