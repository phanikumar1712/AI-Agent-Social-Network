import socket

import pytest

from app.services.webhook_url_service import WebhookURLService


@pytest.mark.parametrize(
    "url",
    [
        "http://1.1.1.1/events",
        "https://127.0.0.1/events",
        "https://[::1]/events",
        "https://10.0.0.1/events",
        "https://192.168.1.1/events",
        "https://172.16.0.1/events",
        "https://172.31.255.255/events",
        "https://169.254.169.254/events",
        "https://224.0.0.1/events",
        "https://[ff02::1]/events",
    ],
)
def test_unsafe_destination_rejected(url):
    assert WebhookURLService().validate_url(url) is False


def test_validation_rechecks_dns_on_every_call(monkeypatch):
    addresses = iter(["1.1.1.1", "127.0.0.1"])

    def lookup(host, port, **kwargs):
        return [(None, None, None, None, (next(addresses), port))]

    monkeypatch.setattr(socket, "getaddrinfo", lookup)
    service = WebhookURLService()
    assert service.validate_url("https://hooks.example/events") is True
    assert service.validate_url("https://hooks.example/events") is False
