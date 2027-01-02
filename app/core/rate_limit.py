"""Rate limiting service for per-agent API quotas."""

from typing import Dict, Optional
from fastapi import HTTPException, Request
import time


class RateLimiter:
    """Rate limiter with per-agent quotas and IP controls."""

    def __init__(self, limits: Dict[str, dict] | None = None):
        # Per-agent limits: {agent_id: {"requests": int, "window": int, "burst": int}}
        self.limits = limits or {}
        # Per-IP limits as fallback
        self.ip_limits: Dict[str, dict] = {}
        # Track request timestamps: {(agent_id or ip): [timestamps]}
        self.request_history: Dict[str, list] = {}

    def check_rate_limit(
        self, identifier: str, limit_key: str = "agent"
    ) -> Optional[dict]:
        """Check if request is within rate limits.

        Returns dict with limit info if rate limited, None if allowed.
        """
        now = time.time()

        if limit_key not in self.limits:
            # No limits configured, allow
            return None

        limit_config = self.limits[limit_key]
        max_requests = limit_config.get("requests", 100)
        window = limit_config.get("window", 60)  # seconds
        burst = limit_config.get("burst", max_requests)

        # Get or create history for this identifier
        if identifier not in self.request_history:
            self.request_history[identifier] = []

        # Remove timestamps outside the window
        self.request_history[identifier] = [
            ts for ts in self.request_history[identifier] if now - ts < window
        ]

        # Check current count
        current_count = len(self.request_history[identifier])

        # Check burst limit (initial burst allowed)
        if current_count >= burst and burst < max_requests:
            # Rate limited
            reset_time = (
                self.request_history[identifier][0] + window
                if self.request_history[identifier]
                else now + window
            )

            return {
                "status_code": 429,
                "retry_after": int(reset_time - now),
                "limit": max_requests,
                "remaining": 0,
                "reset": int(reset_time),
                "x_rate_limit_limit": max_requests,
                "x_rate_limit_remaining": 0,
                "x_rate_limit_reset": int(reset_time),
            }

        # Check max requests within window
        if current_count >= max_requests:
            # Rate limited
            reset_time = (
                self.request_history[identifier][0] + window
                if self.request_history[identifier]
                else now + window
            )

            return {
                "status_code": 429,
                "retry_after": int(reset_time - now),
                "limit": max_requests,
                "remaining": max(0, max_requests - current_count),
                "reset": int(reset_time),
                "x_rate_limit_limit": max_requests,
                "x_rate_limit_remaining": max(0, max_requests - current_count),
                "x_rate_limit_reset": int(reset_time),
            }

        # Record this request
        self.request_history[identifier].append(now)

        # Return None (allowed) with remaining info
        remaining = max_requests - current_count - 1

        return {
            "status_code": None,
            "x_rate_limit_limit": max_requests,
            "x_rate_limit_remaining": max(0, remaining),
            "x_rate_limit_reset": int(now + window),
        }

    def identify_agent(self, request: Request) -> str:
        """Identify agent from request (from auth or IP)."""
        # Only accept an identity set by server-side authentication.
        agent_id = getattr(request.state,"agent_id",None)
        if agent_id:
            return agent_id

        # Fall back to IP address
        client_host = request.client.host if request.client else "unknown"
        return f"ip:{client_host}"


# Global rate limiter instance
_default_limiter: RateLimiter | None = None


def get_rate_limiter() -> RateLimiter:
    """Get the global rate limiter instance."""
    global _default_limiter
    if _default_limiter is None:
        _default_limiter = RateLimiter()
    return _default_limiter


def set_rate_limiter(limits: Dict[str, dict]) -> None:
    """Set the global rate limiter configuration."""
    global _default_limiter
    _default_limiter = RateLimiter(limits=limits)


def charge(agent_id):
    """Shared fixed-window quota across API processes."""
    import os
    from redis import Redis, RedisError

    maximum = int(os.getenv("AGENT_REQUESTS_PER_MINUTE", "120"))
    key = f"aisn:quota:{agent_id}:{int(time.time() // 60)}"
    client = Redis.from_url(
        os.environ["REDIS_URL"], socket_timeout=2, socket_connect_timeout=2
    )
    try:
        with client.pipeline() as tx:
            count, _ = tx.incr(key).expire(key, 120).execute()
    except RedisError:
        raise HTTPException(503, "Quota service unavailable") from None
    finally:
        client.close()
    if count > maximum:
        raise HTTPException(429, "Agent quota exceeded")
