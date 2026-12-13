import json
import logging
from typing import Optional

from ...integrations.event_broker import InternalEvent
from ...integrations.redis_streams import publish_to_redis_streams

logger = logging.getLogger(__name__)


class OutboxPublisher:
    """Publisher that sends committed outbox events to Redis Streams."""
    
    def __init__(self, broker: ... = None):
        self.broker = broker
    
    def publish_event(self, event: InternalEvent) -> Optional[str]:
        """Publish an internal event to Redis Streams.
        
        Returns message ID if successful, None if failed.
        """
        try:
            message_id = publish_to_redis_streams(event)
            logger.info("Published event %s to Redis Streams", event.event_id)
            return message_id
        except Exception as exc:
            logger.error("Failed to publish event %s: %s", event.event_id, exc)
            return None