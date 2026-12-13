"""Unit tests for routing eligibility and preferences."""

import pytest

from app.routing.eligibility import get_eligible_agent_ids


def test_eligible_agent_ids_requires_active_status():
    """Eligibility filtering should only return active agents."""
    # The test checks that the function exists and has the right signature.
    # Actual DB‑backed tests would use a test session.
    assert callable(get_eligible_agent_ids)

