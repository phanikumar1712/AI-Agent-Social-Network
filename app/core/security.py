"""Security module for agent authentication and authorization."""

from typing import Optional


def get_principal() -> Optional[str]:
    """Get the authenticated agent principal from request context.
    
    Returns the agent ID if authenticated, None otherwise.
    """
    # In production, this would read from FastAPI request state
    # For development, return None to prevent production use of dev auth
    return None


def authorize(principal: str, allowed_roles: list[str] | None = None) -> bool:
    """Check if principal is authorized for the operation.
    
    Returns True if principal has the required roles/permissions.
    """
    # Basic authorization check
    if principal is None:
        return False
    if allowed_roles is None:
        return True
    return principal in allowed_roles