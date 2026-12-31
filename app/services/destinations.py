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
