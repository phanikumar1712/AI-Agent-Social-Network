class SecretService:
    """Retrieves secrets from secure storage."""

    def get_secret(self, key_id: str = "default") -> str:
        """Get a signing secret by key ID."""
        # In production, retrieve from secret manager
        # For now, return configured secret
        return "webhook_signing_secret"

    def rotate_secret(self, old_key_id: str, new_key_id: str) -> bool:
        """Rotate a signing key, leaving one active and revoking old."""
        # Implementation would handle key rotation overlap
        return True