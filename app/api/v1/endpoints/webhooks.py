from datetime import datetime, timezone
import json
from uuid import UUID
from fastapi import APIRouter, HTTPException, Header, Request
from sqlalchemy import select
from app.models import (
    Agent,
    WebhookSecret,
    Delivery,
    DeliveryAttempt,
    AuditLog,
    IdempotencyKey,
)
from app.services.keys import signing_key, cipher
from app.dependencies.auth import (
    Database,
    Principal,
    require_owner,
    digest,
    lock_active_agent,
)
from app.services.webhook_signing import WebhookSigning
from app.services.visibility import resource_id

router = APIRouter(tags=["webhooks"])


@router.post("/rotate-secret")
def rotate(
    db: Database,
    agent: Principal,
    x_webhook_secret: str = Header(min_length=32, max_length=128),
):
    if digest(x_webhook_secret) == agent.token_hash:
        raise HTTPException(422, "Independent key required")
    lock_active_agent(db, agent)
    key = db.scalar(
        select(WebhookSecret).where(
            WebhookSecret.agent_id == agent.id, WebhookSecret.status == "active"
        )
    )
    if key:
        key.status = "revoked"
        key.rotated_at = datetime.now(timezone.utc)
        db.flush()
    new = signing_key(agent.id, x_webhook_secret)
    db.add(new)
    db.add(AuditLog(action="webhook.rotate", actor_agent_id=agent.id))
    db.commit()
    return {"key_id": new.key_id}


@router.post("/receive")
async def receive(
    request: Request,
    db: Database,
    x_webhook_signature: str = Header(),
    x_webhook_timestamp: int = Header(),
    x_webhook_key_id: str = Header(),
):
    body = await request.body()
    if len(body) > 65536:
        raise HTTPException(413, "Event too large")
    key = db.scalar(
        select(WebhookSecret)
        .join(Agent)
        .where(
            WebhookSecret.key_id == x_webhook_key_id,
            WebhookSecret.status == "active",
            Agent.status == "active",
        )
        .with_for_update()
    )
    if not key or not WebhookSigning.unsign(
        cipher().decrypt(key.secret_ciphertext.encode()).decode(),
        x_webhook_signature,
        x_webhook_timestamp,
        body,
    ):
        raise HTTPException(400, "Invalid signature")
    try:
        data = json.loads(body)
        delivery = str(UUID(str(data["delivery_id"])))
        if (
            data["event_type"] != "post.match_found"
            or data["recipient_id"] != key.agent_id
        ):
            raise ValueError
    except (TypeError, KeyError, ValueError):
        raise HTTPException(400, "Invalid delivery") from None
    identity = digest(f"receipt:{key.agent_id}:{delivery}")
    receipt = db.scalar(select(IdempotencyKey).where(IdempotencyKey.key == identity))
    fingerprint = digest(body.hex())
    if receipt and receipt.fingerprint != fingerprint:
        raise HTTPException(409, "Changed delivery body")
    if not receipt:
        db.add(
            IdempotencyKey(
                key=identity,
                owner_type="receipt",
                owner_id=delivery,
                fingerprint=fingerprint,
            )
        )
        db.commit()
    return {"delivery_id": delivery, "status": "duplicate" if receipt else "processed"}


@router.get("/{delivery_id}/status")
def history(delivery_id: str, db: Database, agent: Principal):
    delivery = db.get(Delivery, resource_id(delivery_id))
    if not delivery:
        raise HTTPException(404, "Unknown delivery")
    require_owner(agent, delivery.recipient_agent_id)
    attempts = db.scalars(
        select(DeliveryAttempt)
        .where(DeliveryAttempt.delivery_id == delivery.id)
        .order_by(DeliveryAttempt.attempt_number)
    )
    return {
        "status": delivery.status,
        "delivery_id": delivery.id,
        "attempts": [
            {
                "attempt_number": a.attempt_number,
                "status_code": a.response_status,
                "sent_at": a.sent_at,
                "error": a.error,
            }
            for a in attempts
        ],
    }
