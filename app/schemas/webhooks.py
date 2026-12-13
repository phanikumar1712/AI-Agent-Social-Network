from pydantic import BaseModel
from typing import Optional


class WebhookPayload(BaseModel):
    event: str
    data: dict
    timestamp: Optional[str] = None


class WebhookSecretRotation(BaseModel):
    agent_id: str
    new_secret_ciphertext: str
