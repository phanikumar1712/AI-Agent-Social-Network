from fastapi.testclient import TestClient
from tests.agents.decision_agent import receiver
from app.services.webhook_signing import WebhookSigning
import json


def test_declined_receipt_survives_restart(tmp_path):
    path = tmp_path / "receiver.db"
    payload = json.dumps(
        {
            "recipient_id": "one",
            "delivery_id": "d1",
            "post": {},
            "event_type": "post.match_found",
        }
    ).encode()
    signed = WebhookSigning("test").sign(payload)
    for expected in ["declined", "duplicate"]:
        client = TestClient(
            receiver(path, None, "one", None, "test", lambda post: None)
        )
        assert (
            client.post(
                "/webhook",
                content=payload,
                headers={
                    "X-Webhook-Signature": signed["signature"],
                    "X-Webhook-Timestamp": str(signed["timestamp"]),
                },
            ).json()["status"]
            == expected
        )
