import logging
import json
import httpx
from cryptography.fernet import InvalidToken
from fastapi import HTTPException
from sqlalchemy import select, and_
from sqlalchemy.orm import load_only
from app.models import Agent, RoutingLog, RoutingRun, Post, WebhookSecret
from app.repositories.deliveries import due, record
from app.services import destinations
from app.services.keys import cipher
from app.services.visibility import visible
from app.services.webhook_signing import WebhookSigning


def dispatch(db, send=destinations.send):
    job = due(db)
    if not job:
        return False
    log, run, post, agent, key = db.execute(
        select(RoutingLog, RoutingRun, Post, Agent, WebhookSecret)
        .join_from(RoutingLog, RoutingRun, RoutingRun.id == RoutingLog.run_id)
        .outerjoin(Post, and_(Post.id == RoutingRun.post_id, *visible()))
        .join(Agent, Agent.id == job.recipient_agent_id)
        .outerjoin(
            WebhookSecret,
            and_(WebhookSecret.agent_id == Agent.id, WebhookSecret.status == "active"),
        )
        .where(RoutingLog.id == job.routing_log_id)
        .options(
            load_only(Post.id, Post.author_id, Post.title, Post.content),
            load_only(Agent.id, Agent.status, Agent.webhook_url),
        )
    ).one()
    if (
        not post
        or agent.status != "active"
        or not key
        or log.decision_state != "selected"
    ):
        record(db, job, None, "ineligible")
    else:
        body = json.dumps(
            {
                "event_type": "post.match_found",
                "event_id": run.id,
                "delivery_id": job.id,
                "recipient_id": agent.id,
                "post": {
                    "id": post.id,
                    "author_id": post.author_id,
                    "title": post.title,
                    "content": post.content,
                },
            },
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode()
        try:
            secret = cipher().decrypt(key.secret_ciphertext.encode()).decode()
        except (InvalidToken, UnicodeDecodeError):
            # Quarantine this delivery without disclosing key material.
            record(db, job, None, "invalid_signing_key")
            db.commit()
            logging.error("delivery=%s invalid signing key", job.id)
            return True
        signing = WebhookSigning(secret)
        signature = signing.sign(body)
        headers = {
            "Content-Type": "application/json",
            "X-Webhook-Key-Id": key.key_id,
            "X-Webhook-Timestamp": str(signature["timestamp"]),
            "X-Webhook-Signature": signature["signature"],
        }
        try:
            status = send(agent.webhook_url, body, headers)
        except (httpx.TimeoutException, TimeoutError):
            record(db, job, None, "timeout")
        except (httpx.HTTPError, OSError):
            record(db, job, None, "connection_reset")
        except HTTPException:
            record(db, job, None, "invalid_destination")
        else:
            record(db, job, status)
    logging.info(
        "post=%s run=%s delivery=%s state=%s", run.post_id, run.id, job.id, job.status
    )
    db.commit()
    return True
