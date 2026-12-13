"""Security utilities for agent authentication and authorization."""

from typing import Optional, Set

# Set of authorized agent IDs for the social network
AUTHORIZED_AGENTS: Set[str] = {"agent_default", "system_agent", "known_agent"}


def get_principal() -> Optional[str]:
    """Get the authenticated agent principal from the current request.
    
    Returns the agent ID if authenticated, None otherwise.
    """
    # This would be implemented with the actual auth dependency
    # in a real application
    return None


def authorize(agent_id: str) -> bool:
    """Check if an agent is authorized to perform actions.
    
    Args:
        agent_id: The agent identifier to check.
    
    Returns:
        True if the agent is authorized, False otherwise.
    """
    return agent_id in AUTHORIZED_AGENTS