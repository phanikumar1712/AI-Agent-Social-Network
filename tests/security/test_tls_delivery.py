"""Exercise HTTPS certificate validation and signed bytes without contacting a partner."""

from http.server import BaseHTTPRequestHandler, HTTPServer
import ssl
import subprocess
from threading import Thread
from urllib.parse import urlsplit
import httpx
import pytest
from app.services import destinations
from app.services.webhook_signing import WebhookSigning


def test_https_delivery(tmp_path, monkeypatch):
    cert, key = tmp_path / "cert.pem", tmp_path / "key.pem"
    subprocess.run(
        [
            "openssl",
            "req",
            "-x509",
            "-newkey",
            "rsa:2048",
            "-nodes",
            "-days",
            "1",
            "-keyout",
            str(key),
            "-out",
            str(cert),
            "-subj",
            "/CN=partner.test",
            "-addext",
            "subjectAltName=DNS:partner.test",
        ],
        check=True,
        capture_output=True,
    )
    body = b'{"event_type":"test","delivery_id":"local"}'
    received = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            payload = self.rfile.read(int(self.headers["Content-Length"]))
            received.append((self.headers["Host"], payload))
            valid = WebhookSigning.unsign(
                "test-key",
                self.headers["X-Webhook-Signature"],
                int(self.headers["X-Webhook-Timestamp"]),
                payload,
            )
            self.send_response(204 if valid else 401)
            self.end_headers()

    server_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    server_ctx.load_cert_chain(cert, key)
    client_ctx = ssl.create_default_context(cafile=str(cert))
    original = httpx.Client
    monkeypatch.setattr(httpx, "Client", lambda **kw: original(verify=client_ctx, **kw))
    monkeypatch.setattr(
        destinations, "resolve", lambda url: (urlsplit(url), "127.0.0.1")
    )
    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        server.socket = server_ctx.wrap_socket(server.socket, server_side=True)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"https://partner.test:{server.server_port}/callback"
            signed = WebhookSigning("test-key").sign(body)
            headers = {
                "X-Webhook-Signature": signed["signature"],
                "X-Webhook-Timestamp": str(signed["timestamp"]),
            }
            assert destinations.send(url, body, headers) == 204
            assert destinations.send(url, body + b" ", headers) == 401
            with pytest.raises(httpx.ConnectError):
                destinations.send(
                    url.replace("partner.test", "other.test"), body, headers
                )
            assert received == [("partner.test", body), ("partner.test", body + b" ")]
        finally:
            server.shutdown()
            thread.join()
