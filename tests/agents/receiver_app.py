"""Simulated webhook receiver endpoint for test harness."""

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
import hmac
import hashlib
import base64
import time

app = FastAPI(title="Webhook Receiver Test Harness")


def verify_webhook_signature(
    body: bytes,
    signature: str,
    timestamp: int,
    secret: str,
) -> bool:
    """Verify webhook HMAC-SHA256 signature."""
    # Check timestamp freshness (24-hour window)
    current_time = int(time.time())
    age = current_time - timestamp
    
    if abs(age) > 86400:  # 24 hours
        return False
    
    # Verify signature
    sign_string = f"{timestamp}:{body.decode('utf-8')}"
    expected = hmac.new(
        secret.encode('utf-8'),
        sign_string.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    return hmac.compare_digest(expected, signature)


@app.post("/webhook")
async def receive_webhook(request: Request) -> JSONResponse:
    """Receive and process webhook delivery."""
    body = await request.body()
    signature = request.headers.get("X-Webhook-Signature", "")
    timestamp = int(request.headers.get("X-Webhook-Timestamp", "0"))
    
    # Get secret from service (stub)
    secret = "test-secret"
    
    # Verify signature
    if not verify_webhook_signature(body, signature, timestamp, secret):
        raise HTTPException(status_code=400, detail="Invalid signature")
    
    # Parse event data
    import json
    data = json.loads(body)
    delivery_id = data.get("delivery_id", "")
    
    # Durable acknowledgement - record event
    # (stub: just acknowledge receipt)
    
    # Return 2xx to acknowledge processing
    return JSONResponse(
        {"delivery_id": delivery_id, "status": "processed", "attempt": 1},
        status_code=200
    )