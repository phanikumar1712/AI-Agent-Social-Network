from app.services.destinations import resolve
from fastapi import HTTPException
import pytest, socket


@pytest.mark.parametrize(
    "url",
    [
        "http://example.com",
        "https://localhost",
        "https://127.0.0.1",
        "https://[::1]",
        "https://test@host",
        "https://host:8080",
    ],
)
def test_local_rejected(url):
    with pytest.raises(HTTPException):
        resolve(url)


def test_mixed_dns(monkeypatch):
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *a, **kw: [
            (None, None, None, None, ("1.1.1.1", 443)),
            (None, None, None, None, ("10.0.0.1", 443)),
        ],
    )
    with pytest.raises(HTTPException):
        resolve("https://example.com")
