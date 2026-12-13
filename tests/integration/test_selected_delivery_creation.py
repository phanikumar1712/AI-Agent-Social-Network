"""Integration test for selected delivery creation."""

from app.repositories.deliveries import DeliveriesRepository


def test_delivery_creation_basic() -> None:
    """Test that deliveries repository creates and retrieves delivery records."""
    repo = DeliveriesRepository()

    # Create a delivery record
    delivery = repo.create(delivery_id="del-c1", candidate_id="c1", score=0.9)

    # Verify delivery record was created
    assert delivery["delivery_id"] == "del-c1"
    assert delivery["candidate_id"] == "c1"
    assert delivery["score"] == 0.9
    assert delivery["status"] == "pending"

    # Retrieve the delivery record
    retrieved = repo.get(delivery_id="del-c1")
    assert retrieved is not None
    assert retrieved["delivery_id"] == "del-c1"
    assert retrieved["candidate_id"] == "c1"
    assert retrieved["score"] == 0.9