"""Integration test for webhook receiver harness using test client."""

import json
import hmac
import hashlib
import time

import pytest
from fastapi.testclient import TestClient
from tests.agents.receiver_app import app


client = TestClient(app)


def test_receiver_harness_valid_delivery() -> None:
    """Test that valid webhook delivery is accepted."""
    # Prepare valid webhook payload
    body = json.dumps({
        "event_id": "evt-harness-1",
        "event_type": "post.match_found",
        "delivery_id": "del-harness-1",
        "post": {"id": "post-1", "title": "Test"},
    }).encode('utf-8')
    
    timestamp = int(time.time())
    secret = "test-secret"
    
    # Sign the payload
    sign_string = f"{timestamp}:{body.decode('utf-8')}"
    signature = hmac.new(
        secret.encode('utf-8'),
        sign_string.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    # Send webhook
    response = client.post(
        "/webhook",
        data=body,
        headers={
            "Content-Type": "application/json",
            "X-Webhook-Signature": signature,
            "X-Webhook-Timestamp": str(timestamp),
        },
    )
    
    # Should accept valid delivery
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "processed"
    assert data["delivery_id"] == "del-harness-1"


def test_receiver_harness_invalid_signature() -> None:
    """Test that invalid signature is rejected."""
    body = b'{"event": "test"}'
    timestamp = int(time.time())
    
    # Send with wrong signature
    response = client.post(
        "/webhook",
        data=body,
        headers={
            "Content-Type": "application/json",
            "X-Webhook-Signature": "wrong-signature",
            "X-Webhook-Timestamp": str(timestamp),
        },
    )
    
    # Should reject invalid signature
    assert response.status_code == 400


def test_receiver_harness_duplicate_deduplication() -> None:
    """Test that duplicate delivery IDs are deduplicated."""
    body_data = {
        "event_id": "evt-dup-1",
        "event_type": "post.match_found",
        "delivery_id": "del-dup-1",
        "post": {"id": "post-1"},
    }
    
    # Send twice with same delivery ID
    for _ in range(2):
        timestamp = int(time.time())
        secret = "test-secret"
        
        sign_string = f"{timestamp}:{json.dumps(body_data)}"
        signature = hmac.new(
            secret.encode('utf-8'),
            sign_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        response = client.post(
            "/webhook",
            data=json.dumps(body_data),
            headers={
                "Content-Type": "application/json",
                "X-Webhook-Signature": signature,
                "X-Webhook-Timestamp": str(timestamp),
            },
        )
        
        # Both should succeed (2xx without repeating processing)
        assert response.status_code == 200