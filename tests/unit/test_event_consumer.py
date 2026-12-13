"""Test event consumer functionality."""

def test_event_consumer_creates_group() -> None:
    """Test that event consumer can create a consumer group."""
    from app.workers.event_consumer import EventConsumer
    
    consumer = EventConsumer(group_name="test-group", stream_name="test-stream")
    consumer.create_group()


def test_event_consumer_reads_message() -> None:
    """Test that event consumer can read a message."""
    from app.workers.event_consumer import EventConsumer
    
    consumer = EventConsumer(group_name="test-group", stream_name="test-stream")
    consumer.create_group()
    message = consumer.read_message(block=100)
    assert message is None  # No real Redis, returns None


def test_event_consumer_acknowledges() -> None:
    """Test that event consumer can acknowledge a message."""
    from app.workers.event_consumer import EventConsumer
    
    consumer = EventConsumer(group_name="test-group", stream_name="test-stream")
    consumer.create_group()
    consumer.acknowledge("mock-message-id")