"""Check a running staging API without publishing posts."""

import os
import httpx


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
    print("Health, routes and private access checks passed")


if __name__ == "__main__":
    smoke(os.getenv("SMOKE_URL", "http://127.0.0.1:8000"))
