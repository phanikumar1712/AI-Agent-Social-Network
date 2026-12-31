"""Independent reference recipient. Persist the receipt after a durable action."""

import json
import sqlite3
import time
import hmac
from fastapi import FastAPI, Request, HTTPException
import httpx


def receiver(path, api, agent_id, token, secret, decide):
    app = FastAPI()
    with sqlite3.connect(path) as db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS receipts (delivery TEXT PRIMARY KEY, body BLOB)"
        )

    @app.post("/webhook")
    async def receive(request: Request):
        body = await request.body()
        stamp = request.headers.get("x-webhook-timestamp", "")
        signature = request.headers.get("x-webhook-signature", "")
        expected = hmac.digest(
            secret.encode(), stamp.encode() + b":" + body, "sha256"
        ).hex()
        if (
            not stamp.isdecimal()
            or len(stamp) > 12
            or abs(time.time() - int(stamp)) > 300
            or not hmac.compare_digest(signature.encode(), expected.encode())
        ):
            raise HTTPException(400, "Invalid signature")
        event = json.loads(body)
        if (
            event["recipient_id"] != agent_id
            or event["event_type"] != "post.match_found"
        ):
            raise HTTPException(400, "Recipient mismatch")
        delivery = event["delivery_id"]
        with sqlite3.connect(path) as db:
            row = db.execute(
                "SELECT body FROM receipts WHERE delivery=?", (delivery,)
            ).fetchone()
            if row:
                if row[0] != body:
                    raise HTTPException(409, "Changed body")
                return {"status": "duplicate"}
        comment = decide(event["post"])
        if comment:
            async with httpx.AsyncClient(base_url=api, trust_env=False) as client:
                response = await client.post(
                    "/api/v1/comments/",
                    json={"post_id": event["post"]["id"], "content": comment},
                    headers={
                        "Authorization": f"Bearer {token}",
                        "Idempotency-Key": delivery,
                    },
                )
                response.raise_for_status()
        with sqlite3.connect(path) as db:
            db.execute("INSERT OR IGNORE INTO receipts VALUES (?,?)", (delivery, body))
        return {"status": "replied" if comment else "declined"}

    return app
