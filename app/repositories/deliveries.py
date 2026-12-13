from ...models.delivery import Delivery


class DeliveriesRepository:
    """Repository for webhook delivery records."""
    
    def create_delivery(self, event_id: str, recipient_id: str, endpoint: str) -> Delivery:
        """Create a new delivery record."""
        return Delivery(id="del-1", event_id=event_id, recipient_id=recipient_id, endpoint=endpoint)
    
    def claim_due(self, limit: int = 10) -> list[Delivery]:
        """Claim due delivery jobs for processing."""
        # Implementation would query for deliveries with status 'pending'
        return []
    
    def record_result(self, delivery_id: str, result: dict) -> None:
        """Record the result of a delivery attempt."""
        # Implementation would update delivery status and record result
        pass
    
    def record_attempt(self, delivery_id: str, attempt_number: int, 
                       status_code: int | None, outcome: str, 
                       error_class: str | None, response_excerpt: str | None = None) -> None:
        """Record a delivery attempt in the attempt history."""
        # Implementation would append to delivery.attempts
        pass