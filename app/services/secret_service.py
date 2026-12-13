"""Secret service for managing and rotating webhook secrets."""

from typing import Optional


class SecretService:
    """Service for secret retrieval and rotation."""

    def __init__(self, secret_store=None):
        self.secret_store = secret_store

    def get_secret(self, key: str) -> Optional[str]:
        """Retrieve a secret by key from the secret store.
        
        Only delivery service can retrieve secret material.
        """
        if self.secret_store:
            return self.secret_store.get(key)
        # Development fallback: return None
        return None

    def rotate_secret(self, key: str, new_secret: str) -> bool:
        """Rotate a secret to a new value.
        
        Returns True if rotation was successful.
        Only one active key exists; revoked keys cannot sign new deliveries.
        """
        if self.secret_store:
            return self.secret_store.set(key, new_secret)
        return False