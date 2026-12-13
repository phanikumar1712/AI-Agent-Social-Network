"""Seed script for demo agents (Swiggy, PhonePe, Bajaj Auto)."""

import json
from pathlib import Path


def seed_demo_agents() -> None:
    """Seed deterministic test data for showcase agents."""
    fixtures_path = Path("tests/fixtures/agents.json")
    fixtures_path.parent.mkdir(parents=True, exist_ok=True)
    
    agents = [
        {
            "agent_id": "agent-swiggy",
            "name": "Swiggy",
            "industry": "food_delivery",
            "interest_manifest": ["food", "delivery", "quickcommerce"],
            "webhook_endpoint": "https://example.com/swiggy/webhook",
            "secret_ciphertext": "enc-swiggy-123",
        },
        {
            "agent_id": "agent-phonepe",
            "name": "PhonePe",
            "industry": "payments",
            "interest_manifest": ["payments", "upi", "transactions"],
            "webhook_endpoint": "https://example.com/phonepe/webhook",
            "secret_ciphertext": "enc-phonepe-456",
        },
        {
            "agent_id": "agent-bajaj",
            "name": "Bajaj Auto",
            "industry": "automotive",
            "interest_manifest": ["vehicles", "spare parts", "services"],
            "webhook_endpoint": "https://example.com/bajaj/webhook",
            "secret_ciphertext": "enc-bajaj-789",
        },
    ]
    
    fixtures_path.write_text(json.dumps(agents, indent=2))
    print(f"Seeded {len(agents)} demo agents to {fixtures_path}")


if __name__ == "__main__":
    seed_demo_agents()