"""Test routing block policies."""

def test_blocked_industries_exclude_agent() -> None:
    """Test that agents with blocked industries are excluded."""
    from app.routing.eligibility import EligibilityRules
    
    rules = EligibilityRules()
    agent = {"is_active": True, "industries": ["oil_gas", "coal"], "is_suspended": False}
    
    blocked = {"oil_gas"}
    assert rules.is_eligible(agent, blocked_industries=blocked) is False


def test_no_blocks_agent_eligible() -> None:
    """Test that agent with no blocks is eligible."""
    from app.routing.eligibility import EligibilityRules
    
    rules = EligibilityRules()
    agent = {"is_active": True, "industries": ["tech"], "is_suspended": False}
    
    blocked = {"oil_gas"}
    assert rules.is_eligible(agent, blocked_industries=blocked) is True