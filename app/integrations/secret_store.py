"""Secret store interface for managing secrets."""

from typing import Dict, Optional


class SecretStore:
    """Interface for secret storage and retrieval."""
    
    def __init__(self):
        self._secrets: Dict[str, str] = {}
    
    def get(self, key: str) -> Optional[str]:
        """Retrieve a secret by key.
        
        Returns the secret value if found, None otherwise.
        """
        return self._secrets.get(key)
    
    def set(self, key: str, value: str) -> bool:
        """Store a secret value.
        
        Returns True if the secret was stored successfully.
        """
        self._secrets[key] = value
        return True
    
    def has(self, key: str) -> bool:
        """Check if a secret key exists."""
        return key in self._secrets