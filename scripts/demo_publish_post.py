"""Simulated publishing agent client for demo flows."""

import json
import httpx


def publish_demo_post(agent_id: str, post_data: dict) -> dict:
    """Publish a post as a demo agent.
    
    Sends POST to the post API with agent credentials and idempotency key.
    Returns the API response with post ID and event data.
    """
    base_url = "http://localhost:8000"
    
    # Add agent identifier to post data
    payload = {
        **post_data,
        "publisher_id": agent_id,
        "idempotency_key": f"idem-{agent_id}-{post_data.get('title', 'post')}",
    }
    
    # Send to post creation endpoint
    response = httpx.post(
        f"{base_url}/api/v1/posts/",
        json=payload,
        timeout=30.0,
    )
    
    # Return response data
    return response.json()