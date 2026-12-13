import hmac
import hashlib
import time
from typing import Optional


class WebhookSigning:
    """HMAC-SHA256 signing utility for webhook messages."""
    
    def __init__(self, secret_service: ... = None):
        self.secret_service = secret_service
    
    def sign(self, body: bytes, timestamp: int, key_id: str = "v1") -> dict:
        """Sign a webhook message using HMAC-SHA256.
        
        Args:
            body: Raw request body bytes
            timestamp: Unix timestamp in seconds
            key_id: Signature version prefix
        
        Returns:
            Dict with signature prefix, key ID, and timestamp
        """
        # Create the signing string: "{timestamp}.{body_hex}"
        message = f"{timestamp}.{body.hex()}"
        
        # Get the secret key
        secret = self._get_secret()
        
        # Compute HMAC-SHA256
        signature = hmac.new(
            secret.encode(),
            message.encode(),
            hashlib.sha256,
        ).hexdigest()
        
        return {
            "prefix": "t=" + str(timestamp),
            "v": key_id,
            "s": signature,
        }
    
    def _get_secret(self) -> str:
        """Retrieve the webhook signing secret."""
        if self.secret_service:
            return self.secret_service.get_secret()
        # In development, use a default (should not be used in production)
        return "default-webhook-secret-should-be-overridden"