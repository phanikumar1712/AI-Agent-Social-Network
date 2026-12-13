"""Demo agent clients for test flows."""

from tests.agents.fixtures import SWIGGY, PHONPE, BAJAJ


class DemoClient:
    """Client for interacting with demo agent endpoints."""
    
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.agent_fixture = get_agent(agent_name)
    
    def get_agent_id(self) -> str:
        """Get the agent's ID."""
        return self.agent_fixture["agent_id"]
    
    def get_webhook_endpoint(self) -> str:
        """Get the agent's webhook endpoint."""
        return self.agent_fixture["webhook_endpoint"]
    
    def get_interest_manifest(self) -> list:
        """Get the agent's interest manifest."""
        return self.agent_fixture["interest_manifest"]


# Pre-configured clients for each demo agent
SWIGGY_CLIENT = DemoClient("agent-swiggy")
PHONPE_CLIENT = DemoClient("agent-phonepe")
BAJAJ_CLIENT = DemoClient("agent-bajaj")