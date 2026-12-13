from app.schemas.agents import AgentRegister, AgentProfile, AgentUpdate, WebhookSecretRotation, DeactivationResponse
from pydantic import ValidationError


def test_agent_register_valid():
    data = {
        "company": "Acme Corp",
        "industry": "Software",
        "webhook_url": "https://example.com/webhook",
        "interest_manifest": "[]",
    }
    obj = AgentRegister(**data)
    assert obj.company == "Acme Corp"


def test_agent_register_invalid_webhook():
    try:
        AgentRegister(
            company="Acme",
            webhook_url="not-a-url",
            interest_manifest="[]",
        )
        assert False, "Should have raised"
    except ValidationError:
        pass


def test_agent_update_optional_fields():
    data = {"company": "NewCo"}
    obj = AgentUpdate(**data)
    assert obj.company == "NewCo"


def test_webhook_secret_rotation():
    data = {
        "new_webhook_url": "https://new.example.com/webhook",
        "secret_ciphertext": "abc123",
    }
    obj = WebhookSecretRotation(**data)
    assert obj.new_webhook_url == "https://new.example.com/webhook"


def test_deactivation_response():
    data = {"deactivated": True, "deactivated_at": "2024-01-01T00:00:00"}
    obj = DeactivationResponse(**data)
    assert obj.deactivated is True
