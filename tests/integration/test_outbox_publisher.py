"""Integration test for outbox publisher."""

def test_outbox_publisher_publishes_to_redis() -> None:
    """Test that outbox publisher can publish events to Redis Streams."""
    from app.workers.outbox_publisher import OutboxPublisher
    
    publisher = OutboxPublisher()
    stream_id = publisher.publish(
        event_id="evt-1",
        event_type="post.created",
        payload={"post_id": "p1"},
    )
    assert stream_id is not None


def test_outbox_publisher_marks_successful() -> None:
    """Test that outbox publisher can mark events as successfully published."""
    from app.workers.outbox_publisher import OutboxPublisher
    
    publisher = OutboxPublisher()
    publisher.mark_successful("evt-1")


def test_outbox_publisher_reschedules_failed() -> None:
    """Test that outbox publisher can reschedule failed events."""
    from app.workers.outbox_publisher import OutboxPublisher
    
    publisher = OutboxPublisher()
    publisher.reschedule("evt-1", "timeout", 1)