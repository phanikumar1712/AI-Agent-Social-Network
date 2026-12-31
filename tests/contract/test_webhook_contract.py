from app.services.webhook_signing import WebhookSigning
from uuid import uuid4
import json, time


def test_receipt_and_rotation(client, owner):
    agent, h = owner
    path = "/api/v1/webhooks/"
    secret = "S" * 40

    def rotate(key):
        response = client.post(
            path + "rotate-secret", headers={**h, "X-Webhook-Secret": key}
        )
        return response.json()["key_id"]

    kid = rotate(secret)
    body = json.dumps(
        {
            "delivery_id": str(uuid4()),
            "event_type": "post.match_found",
            "recipient_id": agent["agent_id"],
        }
    ).encode()

    def send(stamp, content=body):
        signed = WebhookSigning(secret).sign(body, stamp)
        return client.post(
            path + "receive",
            content=content,
            headers={
                "X-Webhook-Key-Id": kid,
                "X-Webhook-Signature": signed["signature"],
                "X-Webhook-Timestamp": str(stamp),
            },
        )

    now = int(time.time())
    assert send(now, body + b" ").status_code == 400
    assert send(now - 301).status_code == 400
    assert send(now + 400).status_code == 400
    assert send(now).json()["status"] == "processed"
    assert send(now).json()["status"] == "duplicate"
    rotate("T" * 40)
    assert send(now).status_code == 400
