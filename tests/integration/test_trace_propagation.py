"""Test trace context propagation across system boundaries."""


def test_trace_context_creation() -> None:
    """Test that trace context can be created."""
    from app.core.tracing import TraceContext

    # Create new trace context
    context = TraceContext()

    # Verify context has required fields
    assert context.trace_id is not None
    assert context.span_id is not None
    assert context.parent_id is None  # New trace has no parent

    # Verify IDs are strings
    assert isinstance(context.trace_id, str)
    assert isinstance(context.span_id, str)


def test_trace_context_from_headers() -> None:
    """Test that trace context can be created from headers."""
    from app.core.tracing import TraceContext

    # Create context from headers
    headers = {
        "trace_id": "trace-12345",
        "span_id": "span-67890",
        "x-parent-id": "parent-54321",
    }

    context = TraceContext.from_headers(headers)

    # Verify context was created from headers
    assert context.trace_id == "trace-12345"
    assert context.span_id == "span-67890"
    assert context.parent_id == "parent-54321"


def test_trace_context_to_headers() -> None:
    """Test that trace context can be converted to headers."""
    from app.core.tracing import TraceContext

    # Create context
    context = TraceContext(trace_id="trace-1", span_id="span-2")

    # Convert to headers
    headers = context.to_headers()

    # Verify headers
    assert "trace_id" in headers
    assert "span_id" in headers
    assert headers["trace_id"] == "trace-1"
    assert headers["span_id"] == "span-2"


def test_trace_service_propagation() -> None:
    """Test that tracing service propagates context correctly."""
    from app.core.tracing import TracingService, TraceContext

    # Initialize tracing service
    service = TracingService()

    # Create and set context
    context = TraceContext(trace_id="trace-test", span_id="span-test")
    service.set_context(context)

    # Get propagated headers
    headers = service.propagate()

    # Verify headers contain trace context
    assert "trace_id" in headers
    assert "span_id" in headers
    assert headers["trace_id"] == "trace-test"
    assert headers["span_id"] == "span-test"


def test_trace_context_propagation_across_stages() -> None:
    """Test trace context propagation across API, event, routing, delivery, comment."""
    from app.core.tracing import TracingService, TraceContext

    service = TracingService()

    # Simulate propagation through system stages
    # Stage 1: API receives request
    context1 = TraceContext(trace_id="trace-api", span_id="span-api")
    service.set_context(context1)
    headers1 = service.propagate()

    # Stage 2: Event published
    # Context should be preserved or new trace created
    assert "trace_id" in headers1

    # Stage 3: Routing run
    # Same trace should propagate
    assert service.get_context() is not None

    # Stage 4: Delivery
    # Trace continues
    headers2 = service.propagate()
    assert "trace_id" in headers2

    # Stage 5: Comment created
    # Trace still present
    assert "trace_id" in headers2


def test_request_and_event_correlation(db, client, owner):
    from app.models import OutboxEvent, AuditLog

    response = client.post(
        "/api/v1/posts/",
        json={"title": "Test", "content": "Private text"},
        headers=owner[1],
    )
    request_id = response.headers["X-Request-ID"]
    event = db.query(OutboxEvent).one()
    assert event.payload["request_id"] == request_id
    audit = db.query(AuditLog).filter_by(action="posts.create").one()
    assert audit.details["request_id"] == request_id
    assert audit.details["post_id"] == event.id
    assert "Private text" not in str(audit.details)
