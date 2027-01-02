"""Exercise signed receipts against the API and its persisted idempotency records."""

import json
from uuid import uuid4
import time

import pytest

from app.models import IdempotencyKey, WebhookSecret
from app.services.webhook_signing import WebhookSigning

base = "/api/v1/webhooks/"


@pytest.fixture
def receipt(client, owner):
    profile, headers = owner
    secret = "S" * 40
    kid = client.post(
        base + "rotate-secret", headers={**headers, "X-Webhook-Secret": secret}
    ).json()["key_id"]
    event = {
        "delivery_id": str(uuid4()),
        "recipient_id": profile["agent_id"],
        "event_type": "post.match_found",
    }

    def send(changes=None, age=0):
        body = json.dumps({**event, **(changes or {})}).encode()
        signed = WebhookSigning(secret).sign(body, int(time.time()) - age)
        return client.post(
            base + "receive",
            content=body,
            headers={
                "X-Webhook-Key-Id": kid,
                "X-Webhook-Signature": signed["signature"],
                "X-Webhook-Timestamp": str(signed["timestamp"]),
            },
        )

    return send


@pytest.mark.parametrize(
    "changes,status",
    [
        ({"event_type": "unknown"}, 400),
        ({"recipient_id": str(uuid4())}, 400),
        ({"delivery_id": None}, 400),
        ({"delivery_id": 1234}, 400),
        ({"extra": "x" * 65536}, 413),
    ],
)
def test_invalid_delivery_does_not_consume_receipt(receipt, changes, status, db):
    assert receipt(changes).status_code == status
    assert db.query(IdempotencyKey).count() == 0
    assert receipt().json()["status"] == "processed"


def test_retries_are_scoped_to_the_original_payload(receipt, db):
    assert receipt(age=301).status_code == 400
    first = receipt().json()
    assert first["status"] == "processed"
    assert receipt(age=1).json() == {**first, "status": "duplicate"}
    assert receipt({"extra": "changed"}).status_code == 409
    assert db.query(IdempotencyKey).count() == 1


def test_missing_active_key_can_be_replaced_without_reusing_credentials(
    client, owner, db
):
    _, headers = owner
    db.query(WebhookSecret).update({"status": "revoked"})
    token = headers["Authorization"].split()[1]
    for secret, status in [(token, 422), ("s" * 40, 200)]:
        response = client.post(
            base + "rotate-secret", headers={**headers, "X-Webhook-Secret": secret}
        )
        assert response.status_code == status
        assert secret not in response.text
    assert db.query(WebhookSecret).filter_by(status="active").count() == 1
