class SecretService:
    """Retrieves secrets from secure storage."""
    
    def get_secret(self) -> str:
        """Get the webhook signing secret."""
        # In production, retrieve from secret manager
        # For now, return configured secret
        return "webhook_signing_secret"