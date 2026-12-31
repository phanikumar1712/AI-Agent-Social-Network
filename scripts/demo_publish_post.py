"""Publish with the same authenticated contract used by the live demo."""

import httpx


def publish_demo_post(
    client: httpx.Client, agent_id: str, token: str, post_data: dict, request_key: str
) -> dict:
    response = client.post(
        "/api/v1/posts/",
        json={**post_data, "author_id": agent_id},
        headers={"Authorization": f"Bearer {token}", "Idempotency-Key": request_key},
    )
    response.raise_for_status()
    return response.json()
