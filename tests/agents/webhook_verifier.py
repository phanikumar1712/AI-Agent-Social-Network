"""Webhook verifier for test harness - validates HMAC signatures."""

import hmac
import hashlib
import base64
import time


class WebhookVerifier:
    """Verify incoming webhook signatures and timestamps."""
    
    def __init__(self, secret: str):
        self.secret = secret
    
    def verify(self, body: bytes, signature: str, timestamp: int) -> bool:
        """Verify webhook signature and timestamp freshness.
        
        Returns True if signature is valid and timestamp is within acceptable window.
        """
        # Check timestamp freshness (24-hour window)
        current_time = int(time.time())
        age = current_time - timestamp
        
        if abs(age) > 86400:  # 24 hours
            return False
        
        # Verify signature
        sign_string = f"{timestamp}:{body.decode('utf-8')}"
        expected = hmac.new(
            self.secret.encode('utf-8'),
            sign_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(expected, signature)
    
    def is_replay(self, timestamp: int, window_seconds: int = 300) -> bool:
        """Check if timestamp indicates a replayed event."""
        current_time = int(time.time())
        age = abs(current_time - timestamp)
        return age < window_seconds