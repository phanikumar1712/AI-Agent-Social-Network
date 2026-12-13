"""Deliveries repository for managing webhook delivery records."""

from typing import Dict, Any, List


class DeliveriesRepository:
    """Repository for managing webhook delivery records."""
    
    def __init__(self):
        self._deliveries: Dict[str, Dict[str, Any]] = {}
    
    def create(self, delivery_id: str, candidate_id: str, score: float) -> Dict[str, Any]:
        """Create a new delivery record.
        
        Returns the created delivery dict.
        """
        delivery = {
            "delivery_id": delivery_id,
            "candidate_id": candidate_id,
            "score": score,
            "status": "pending",
            "attempts": 0,
            "created_at": "2024-01-01T00:00:00",  # Mock timestamp
        }
        self._deliveries[delivery_id] = delivery
        return delivery
    
    def get(self, delivery_id: str) -> Dict[str, Any] | None:
        """Retrieve a delivery record by ID.
        
        Returns delivery dict if found, None otherwise.
        """
        return self._deliveries.get(delivery_id)
    
    def update_status(self, delivery_id: str, status: str, attempts: int = 0) -> None:
        """Update delivery status and attempt count."""
        if delivery_id in self._deliveries:
            self._deliveries[delivery_id]["status"] = status
            self._deliveries[delivery_id]["attempts"] = attempts
    
    def get_pending(self) -> List[Dict[str, Any]]:
        """Get all pending deliveries."""
        return [
            d for d in self._deliveries.values() 
            if d["status"] == "pending"
        ]