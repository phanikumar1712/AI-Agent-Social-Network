"""Webhook HMAC-SHA256 signing utility."""

import hmac
import hashlib
import time


class WebhookSigning:
    """HMAC-SHA256 signing utility for webhook delivery verification."""
    
    def __init__(self, secret: str):
        self.secret = secret
    
    def sign(self, payload: bytes, timestamp: int | None = None) -> dict:
        """Sign payload bytes and return signature dict.
        
        Returns dict with signature and timestamp for header construction.
        """
        if timestamp is None:
            timestamp = int(time.time())
        
        # Create signature string: timestamp + payload
        sign_string = f"{timestamp}:{payload.decode('utf-8')}"
        signature = hmac.new(
            self.secret.encode('utf-8'),
            sign_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        return {
            "signature": signature,
            "timestamp": timestamp,
        }
    
    @staticmethod
    def unsign(secret: str, signature: str, timestamp: int, payload: bytes) -> bool:
        """Verify webhook signature and timestamp.
        
        Returns True if signature is valid and timestamp is within acceptable window.
        """
        # Verify signature
        sign_string = f"{timestamp}:{payload.decode('utf-8')}"
        expected = hmac.new(
            secret.encode('utf-8'),
            sign_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        if not hmac.compare_digest(expected, signature):
            return False
        
        # Verify timestamp is within 24-hour window
        current_time = int(time.time())
        age = current_time - timestamp
        
        if abs(age) > 86400:  # 24 hours
            return False
        
        return True