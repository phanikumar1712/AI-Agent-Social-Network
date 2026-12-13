"""Test routing notification preferences."""

def test_notifications_disabled_agent_not_eligible() -> None:
    """Test that agent with notifications disabled is not eligible."""
    from ...routing.scoring import Scoring
    from ...routing.eligibility import EligibilityRules
    
    rules = EligibilityRules()
    agent = {"is_active": True, "notifications_enabled": False}
    
    assert Scoring.apply_notification_preferences(agent) is False


def test_notifications_enabled_agent_eligible() -> None:
    """Test that agent with notifications enabled is eligible."""
    from ...routing.scoring import Scoring
    from ...routing.eligibility import EligibilityRules
    
    rules = EligibilityRules()
    agent = {"is_active": True, "notifications_enabled": True}
    
    assert Scoring.apply_notification_preferences(agent) is True