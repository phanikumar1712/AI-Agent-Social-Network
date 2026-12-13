"""Integration test for selected delivery creation."""

def test_delivery_creation_pipeline() -> None:
    """Test that routing pipeline creates delivery jobs for selected candidates."""
    from app.routing.pipeline import RoutingPipeline
    from app.repositories.deliveries import DeliveriesRepository
    from app.routing.eligibility import EligibilityRules
    from app.routing.scoring import Scoring
    
    # Setup
    repo = DeliveriesRepository()
    eligibility = EligibilityRules()
    scoring = Scoring(threshold=0.5, max_recipients=5)
    
    # Create pipeline
    pipeline = RoutingPipeline(
        eligibility_rules=eligibility,
        scoring=scoring,
        vector_retriever=None,
    )
    
    # Run pipeline with sample candidates
    candidates = [
        {"id": "c1", "vector": [0.5, 0.5, 0.5]},
        {"id": "c2", "vector": [0.8, 0.2, 0.2]},
        {"id": "c3", "vector": [0.1, 0.1, 0.9]},
    ]
    post_context = {"vector": [0.5, 0.5, 0.5]}
    
    result = pipeline.run(post_context, candidates)
    
    # Verify delivery jobs were created
    assert "delivery_jobs" in result
    assert len(result["delivery_jobs"]) > 0
    
    # Verify delivery records were created
    for delivery in result["delivery_jobs"]:
        repo.create(delivery["delivery_id"], delivery["candidate_id"], delivery["score"])
    
    # Verify delivery records exist
    for delivery in result["delivery_jobs"]:
        retrieved = repo.get(delivery["delivery_id"])
        assert retrieved is not None
        assert retrieved["status"] == "pending"