"""Integration test for outbox repository."""

def test_outbox_repository_insert() -> None:
    """Test that outbox repository can insert events."""
    from app.repositories.outbox import OutboxRepository
    
    repo = OutboxRepository()
    repo.insert(
        event_id="evt-1",
        event_type="post.created",
        payload={"post_id": "p1"},
        occurred_at="2024-01-01T00:00:00",
    )


def test_outbox_repository_claim() -> None:
    """Test that outbox repository can claim events."""
    from app.repositories.outbox import OutboxRepository
    
    repo = OutboxRepository()
    claimed = repo.claim(limit=5)
    assert isinstance(claimed, list)


def test_outbox_repository_mark_published() -> None:
    """Test that outbox repository can mark events as published."""
    from app.repositories.outbox import OutboxRepository
    
    repo = OutboxRepository()
    repo.mark_published("evt-1")