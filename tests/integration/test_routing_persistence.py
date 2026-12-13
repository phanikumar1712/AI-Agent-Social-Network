"""Test routing run persistence."""

def test_routing_run_creation() -> None:
    """Test that a routing run can be created with proper metadata."""
    from ...models.routing import RoutingRun
    from ...repositories.routing import RoutingRepository
    
    repo = RoutingRepository()
    run = RoutingRun(
        run_id="run-1", post_id="post-1", threshold=0.75,
        model_name="hf", candidate_count=10, selected_count=3
    )
    created = repo.create_run(run)
    assert created.run_id == "run-1"
    assert created.threshold == 0.75


def test_routing_decision_persistence() -> None:
    """Test that candidate decisions are persisted within a routing run."""
    from ...repositories.routing import RoutingRepository
    
    repo = RoutingRepository()
    repo.add_decision("run-1", "agent-1", "selected", 0.85, "high_relevance")
    repo.add_decision("run-1", "agent-2", "below_threshold", 0.60, "low_score")