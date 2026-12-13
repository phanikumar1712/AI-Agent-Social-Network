from ...models.routing import RoutingRun


class RoutingRepository:
    """Repository for routing run persistence and candidate decision storage."""
    
    def create_run(self, run: RoutingRun) -> RoutingRun:
        """Create a new routing run record."""
        # Implementation would persist to database
        return run
    
    def add_decision(self, run_id: str, candidate_id: str, decision: str, 
                     score: float, reason_code: str | None = None) -> None:
        """Add a candidate decision to a routing run.
        
        decision: 'selected', 'below_threshold', 'excluded'
        """
        # Implementation would persist candidate decision
        pass
    
    def get_run(self, run_id: str) -> RoutingRun | None:
        """Get a routing run by ID."""
        # Implementation would query database
        return None