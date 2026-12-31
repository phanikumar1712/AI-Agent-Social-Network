from __future__ import annotations
from app.schemas.events import InternalEvent

from typing import Protocol, Optional, Dict, Any


class EventBroker(Protocol):
    """Protocol for publishing internal events to an external transport.

    Implementations must be stateless or thread-safe; the caller is responsible
    for managing connections and retries.
    """

    def publish(self, event: InternalEvent) -> Optional[str]:
        """Publish a versioned internal event.

        Returns a message ID or identifier if the publish was accepted,
        otherwise ``None`` (the event is still considered pending).
        """
        ...

    def close(self) -> None:
        """Gracefully shut down the broker connection, if any."""
        ...


class DummyBroker:
    """Stub broker used in tests or when no external transport is configured.

    All ``publish`` calls are no-ops; the method returns ``None`` so the
    caller can decide how to handle the pending event.
    """

    def publish(self, event: InternalEvent) -> None:
        # No-op: in production this would write to Kafka, Redis, etc.
        return None

    def close(self) -> None:
        return None
