from ...core.config import RetrievalConfig


class EligibilityRules:
    """Determine agent eligibility for routing based on platform policies."""
    
    def __init__(self, config: RetrievalConfig | None = None):
        self.config = config or RetrievalConfig()
    
    def is_eligible(self, agent: dict, blocked_industries: set | None = None, 
                    blocked_platforms: set | None = None) -> bool:
        """Check if an agent is eligible for routing.
        
        Returns True if agent passes all eligibility checks.
        """
        # Check if agent is active
        if not agent.get("is_active", False):
            return False
        
        # Check if agent is suspended/deactivated
        if not agent.get("is_suspended", True):
            return False
        
        # Check platform industry blocks
        agent_industries = set(agent.get("industries", []))
        if blocked_industries and agent_industries & blocked_industries:
            return False
        
        # Check platform platform blocks
        agent_platforms = set(agent.get("platforms", []))
        if blocked_platforms and agent_platforms & blocked_platforms:
            return False
        
        return True