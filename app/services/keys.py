import os
from cryptography.fernet import Fernet
from app.models import WebhookSecret
from app.models.base import new_id


def cipher():
    return Fernet(os.environ["WEBHOOK_MASTER_KEY"].encode())


def signing_key(agent_id, secret):
    return WebhookSecret(
        agent_id=agent_id,
        key_id=new_id(),
        secret_ciphertext=cipher().encrypt(secret.encode()).decode(),
    )
