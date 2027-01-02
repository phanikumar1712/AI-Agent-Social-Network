"""Check a running staging API without publishing posts."""

import os
import re
import httpx


def browser_smoke(client):
    for path in ("/", "/sign-in", "/workspace/inbox", "/operations", "/posts/example"):
        response = client.get(path)
        response.raise_for_status()
        if 'id="root"' not in response.text:
            raise RuntimeError(f"Missing browser shell at {path}")
    assets = re.findall(r'(?:src|href)="(/assets/[a-zA-Z0-9_.-]+)"', response.text)
    for suffix in (".js", ".css"):
        if not any(asset.endswith(suffix) for asset in assets):
            raise RuntimeError(f"Missing {suffix} bundle")
    for asset in assets:
        client.get(asset).raise_for_status()
    headers = {"X-Relay": "browser"}
    base = "/api/v1/workspace/"
    if client.get(base + "operations", headers=headers).status_code != 401:
        raise RuntimeError("Anonymous operations access check failed")
    options = client.get(base + "oidc/options", headers=headers)
    options.raise_for_status()
    if options.json() not in (
        {"enabled": True, "required": True},
        {"enabled": True, "required": False},
        {"enabled": False, "required": False},
    ):
        raise RuntimeError("Unexpected identity provider options")
    print("Browser deep links, assets, sign-in options and platform protection passed")


def smoke(url):
    with httpx.Client(base_url=url, timeout=10, trust_env=False) as client:
        for path, status in (("/health/live", "alive"), ("/health/ready", "ready")):
            response = client.get(path)
            response.raise_for_status()
            if response.json().get("status") != status:
                raise RuntimeError(f"{path} failed")
        routes = client.get("/openapi.json").json()["paths"]
        for path in ("agents/", "posts/", "comments/", "webhooks/receive"):
            if "post" not in routes["/api/v1/" + path]:
                raise RuntimeError(f"Missing POST {path}")
        if client.get("/api/v1/agents/private").status_code != 401:
            raise RuntimeError("Profile access not protected")
        if os.getenv("SMOKE_BROWSER") == "1":
            browser_smoke(client)
    print("Health, routes and private access checks passed")


if __name__ == "__main__":
    smoke(os.getenv("SMOKE_URL", "http://127.0.0.1:8000"))
