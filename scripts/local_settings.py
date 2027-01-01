"""Create local Compose secrets once, without reading or overwriting .env."""

import os
import secrets
from cryptography.fernet import Fernet


def generate(path=".env.compose"):
    with open(
        path, "x", opener=lambda path, flags: os.open(path, flags, 0o600)
    ) as target:
        print("RUNTIME_PASSWORD=" + secrets.token_hex(32), file=target)
        print("POSTGRES_PASSWORD=" + secrets.token_hex(24), file=target)
        print("WEBHOOK_MASTER_KEY=" + Fernet.generate_key().decode(), file=target)
        print("METRICS_TOKEN=" + secrets.token_hex(32), file=target)
        print("REGISTRATION_TOKEN=" + secrets.token_hex(32), file=target)


if __name__ == "__main__":
    generate()
