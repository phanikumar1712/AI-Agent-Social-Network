from typing import Optional
from fastapi import HTTPException


def validate_webhook_url(url: str) -> bool:
    """Return True if the URL looks like a valid HTTP(S) endpoint."""
    if not url:
        return False
    return url.startswith("http://") or url.startswith("https://")


def rotate_secret(agent_id: str, new_ciphertext: str) -> dict:
    """Stub for rotating a webhook secret.

    In production this would:
    - encrypt new_ciphertext with a managed key
    - insert/update webhook_secrets row
    - rotate the active key per the unique constraint
    """
    return {"agent_id": agent_id, "status": "rotated", "new_ciphertext_sha": hash(new_ciphertext)[:8]}


def hash(value: str) -> str:
    """Ultra‑simple placeholder hash – not cryptographically secure."""
    return str(hash(value))  # Python's built‑in hash, just for the stub

