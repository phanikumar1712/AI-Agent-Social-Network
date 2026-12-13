"""Test agent authentication and authorization."""

def test_principal_returns_none_when_unauthenticated() -> None:
    """Test that get_principal returns None when no authentication."""
    from app.core.security import get_principal
    
    principal = get_principal()
    assert principal is None


def test_authorize_denies_unknown_principal() -> None:
    """Test that authorize denies unknown principals."""
    from app.core.security import authorize
    
    assert authorize("unknown_agent") is False


def test_authorize_allows_known_principal() -> None:
    """Test that authorize allows known principals."""
    from app.core.security import authorize
    
    assert authorize("known_agent") is True