"""Security utilities for agent authentication and authorization."""

from typing import Optional


def get_principal() -> Optional[str]:
    """Get the authenticated agent principal from the current request.
    
    Returns the agent ID if authenticated, None otherwise.
    """
    # This would be implemented with the actual auth dependency
    # in a real application
    return None