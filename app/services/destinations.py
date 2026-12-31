"""Resolve once per attempt and connect only to a validated public address."""

import ipaddress
import socket
from urllib.parse import urlsplit
from fastapi import HTTPException


def resolve(url):
    try:
        parsed = urlsplit(url)
        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or parsed.username is not None
            or parsed.port not in (None, 443)
            or parsed.fragment
            or "\\" in url
            or not url.isascii()
        ):
            raise ValueError
        addresses = [
            ipaddress.ip_address(item[4][0])
            for item in socket.getaddrinfo(
                parsed.hostname, 443, type=socket.SOCK_STREAM
            )
        ]
        if not addresses or any(
            not addr.is_global or addr.is_multicast for addr in addresses
        ):
            raise ValueError
        return parsed, str(addresses[0])
    except (ValueError, OSError, UnicodeError):
        raise HTTPException(422, "A public HTTPS webhook is required") from None


def send(url, body, headers):
    """Pin the checked IP for TCP while retaining hostname verification and SNI."""
    import httpx

    parsed, address = resolve(url)
    target = httpx.URL(url).copy_with(host=address)
    with httpx.Client(trust_env=False, follow_redirects=False, timeout=5) as client:
        with client.stream(
            "POST",
            target,
            content=body,
            headers={**headers, "Host": parsed.hostname},
            extensions={"sni_hostname": parsed.hostname},
        ) as response:
            return response.status_code
