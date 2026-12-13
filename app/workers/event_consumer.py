from ...integrations.redis_streams import consume_from_redis_streams
from ...integrations.event_broker import InternalEvent

class EventConsumer:
    """Consumer that reads events from Redis Streams and processes them."""
    
    def __init__(self, batch_size: int = 10, max_retries: int = 3):
        self.batch_size = batch_size
        self.max_retries = max_retries
    
    def consume(self) -> list[InternalEvent]:
        """Consume a batch of events from Redis Streams.
        
        Returns list of InternalEvent objects ready for processing.
        """
        events = consume_from_redis_streams(self.batch_size)
        return events
    
    def acknowledge(self, event_id: str) -> None:
        """Acknowledge that an event has been successfully processed."""
        # Implementation would mark event as processed in outbox
        pass
    
    def reject(self, event_id: str, requeue: bool = True) -> None:
        """Reject/requeue an event for retry or dead-letter queue."""
        pass