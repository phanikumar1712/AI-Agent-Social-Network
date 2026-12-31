import hmac
import time


class WebhookSigning:
    def __init__(self, secret: str):
        self.secret = secret

    def sign(self, payload: bytes, timestamp: int | None = None):
        stamp = int(time.time()) if timestamp is None else timestamp
        signed = str(stamp).encode() + b":" + payload
        return {
            "signature": hmac.digest(self.secret.encode(), signed, "sha256").hex(),
            "timestamp": stamp,
        }

    @staticmethod
    def unsign(secret, signature, timestamp, payload):
        if abs(int(time.time()) - timestamp) > 300:
            return False
        expected = WebhookSigning(secret).sign(payload, timestamp)["signature"]
        return hmac.compare_digest(expected.encode(), signature.encode())
