"""Demo agent fixture vectors for integration tests."""

from tests.fixtures.agents import AGENTS


# Pre-loaded agent fixtures for test reuse
SWIGGY = AGENTS["agent-swiggy"]
PHONPE = AGENTS["agent-phonepe"]
BAJAJ = AGENTS["agent-bajaj"]

# Interest manifest lookups
INTEREST_FOOD = "food"
INTEREST_PAYMENTS = "payments"
INTEREST_VEHICLES = "vehicles"


def get_agent(name: str) -> dict:
    """Get agent fixture by name."""
    return AGENTS[name]