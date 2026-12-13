"""Tracing service for propagating request/event context across system boundaries."""

from typing import Optional, Dict, Any
from datetime import datetime


class TraceContext:
    """Trace context propagated across API, event, routing, delivery, and comment stages."""
    
    # Standard trace context keys
    TRACE_ID = "trace_id"
    SPAN_ID = "span_id"
    PARENT_ID = "parent_id"
    
    def __init__(self, 
                 trace_id: Optional[str] = None,
                 span_id: Optional[str] = None,
                 parent_id: Optional[str] = None,
                 headers: Optional[Dict[str, Any]] = None):
        self.trace_id = trace_id or self._generate_id()
        self.span_id = span_id or self._generate_id()
        self.parent_id = parent_id
        self.headers = headers or {}
        self.started_at = datetime.utcnow()
    
    def _generate_id(self) -> str:
        """Generate a stable trace/span ID."""
        import uuid
        return str(uuid.uuid4())[:8]
    
    def to_headers(self) -> Dict[str, str]:
        """Convert trace context to HTTP headers for propagation."""
        return {
            self.TRACE_ID: self.trace_id,
            self.SPAN_ID: self.span_id,
            "x-parent-id": self.parent_id or "",
        }
    
    @classmethod
    def from_headers(cls, headers: Dict[str, Any]) -> "TraceContext":
        """Create trace context from incoming HTTP headers."""
        return cls(
            trace_id=headers.get(cls.TRACE_ID),
            span_id=headers.get(cls.SPAN_ID),
            parent_id=headers.get("x-parent-id"),
            headers=headers,
        )


class TracingService:
    """Service for propagating trace context through system boundaries."""
    
    def __init__(self):
        self._context: Optional[TraceContext] = None
    
    def set_context(self, context: TraceContext | None) -> None:
        """Set current trace context."""
        self._context = context
    
    def get_context(self) -> Optional[TraceContext]:
        """Get current trace context."""
        return self._context
    
    def propagate(self) -> Dict[str, str]:
        """Get trace context headers for propagation to next stage."""
        if self._context:
            return self._context.to_headers()
        return {}


# Global tracing instance
_tracing_service: TracingService | None = None


def get_tracing_service() -> TracingService:
    """Get the global tracing service instance."""
    global _tracing_service
    if _tracing_service is None:
        _tracing_service = TracingService()
    return _tracing_service


def set_tracing_service(service: TracingService) -> None:
    """Set the global tracing service instance."""
    global _tracing_service
    _tracing_service = service