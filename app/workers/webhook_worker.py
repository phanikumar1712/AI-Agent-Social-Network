import logging
import json
import httpx
from fastapi import HTTPException
from sqlalchemy import select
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
    log = db.get(RoutingLog, job.routing_log_id)
    run = db.get(RoutingRun, log.run_id)
    post = db.scalar(select(Post).where(Post.id == run.post_id, *visible()))
    agent = db.get(Agent, job.recipient_agent_id)
    key = db.scalar(
        select(WebhookSecret).where(
            WebhookSecret.agent_id == agent.id, WebhookSecret.status == "active"
        )
    )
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
        signing = WebhookSigning(
            cipher().decrypt(key.secret_ciphertext.encode()).decode()
        )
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
