class SecretStore:
    """Interface for secret storage and retrieval."""
    
    def get_secret(self, key_id: str) -> str:
        """Retrieve a secret by key ID."""
        # Implementation would connect to KMS or secret manager
        return "default_secret"
    
    def rotate_secret(self, old_key_id: str, new_key_id: str) -> bool:
        """Rotate a signing key."""
        # Implementation would handle key rotation
        return True