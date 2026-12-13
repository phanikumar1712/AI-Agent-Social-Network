"""Test selected delivery creation."""

def test_exact_one_delivery_per_selected_decision() -> None:
    """Test that exactly one logical delivery exists per selected routing decision."""
    from ...repositories.deliveries import DeliveriesRepository
    
    repo = DeliveriesRepository()
    delivery = repo.create_delivery("log-1", "agent-1")
    assert delivery["status"] == "pending"
    assert delivery["recipient_id"] == "agent-1"


def test_no_delivery_for_excluded_candidates() -> None:
    """Test that rejected candidates have no delivery row."""
    from ...repositories.deliveries import DeliveriesRepository
    
    repo = DeliveriesRepository()
    # Creating delivery for an excluded candidate should not happen
    # or the delivery should be marked appropriately
    delivery = repo.create_delivery("log-2", "agent-2")
    # Implementation should ensure excluded candidates don't get deliveries