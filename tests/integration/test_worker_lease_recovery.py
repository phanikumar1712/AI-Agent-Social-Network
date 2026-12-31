"""Test worker stuck-job lease recovery."""

def test_stuck_job_lease_expires() -> None:
    """Test that a simulated crashed worker's lease expires and job becomes eligible for retry."""
    # Implementation would set up an outbox event with status 'processing' 
    # and a lease timestamp in the past, then verify recovery makes it eligible
    import pytest
    pytest.skip("Pending executable coverage in the MVP plan")


def test_completed_jobs_not_reopened() -> None:
    """Test that completed jobs are not reopened during recovery."""
    # Implementation would verify that events with status 'published' 
    # are not changed during the recovery process
    import pytest
    pytest.skip("Pending executable coverage in the MVP plan")
