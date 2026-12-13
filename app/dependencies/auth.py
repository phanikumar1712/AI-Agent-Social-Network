"""Authentication dependency for resolving agent principal."""

from typing import Optional


def get_current_agent() -> Optional[str]:
    """Get the current authenticated agent ID.
    
    In a real implementation, this would resolve the agent from
    authentication headers or session.
    
    Returns:
        Agent ID if authenticated, None otherwise
    """
    return None