"""API middleware including rate limiting."""

from fastapi import FastAPI, Request, Response
from fastapi.middleware.base importMiddlewareMixin
from app.core.rate_limit import get_rate_limiter, set_rate_limit


def add_rate_limit_middleware(app: FastAPI, limits_config: dict | None = None) -> None:
    """Add rate limiting middleware to FastAPI app.
    
    Args:
        app: FastAPI application instance
        limits_config: Per-endpoint or per-agent rate limit configuration
    """
    if limits_config:
        set_rate_limiter(limits_config)
    
    limiter = get_rate_limiter()
    
    @app.middleware("http")
    async def rate_limit_middleware(request: Request, call_next) -> Response:
        """Middleware that enforces rate limits on each request."""
        # Check rate limit
        identifier = limiter.identify_agent(request)
        limit_info = limiter.check_rate_limit(identifier, limit_key="agent")
        
        # Apply rate limit response if exceeded
        if limit_info and limit_info.get("status_code") == 429:
            from fastapi.responses import JSONResponse
            
            return JSONResponse(
                content={
                    "error": "rate_limit_exceeded",
                    "message": "Too many requests",
                    "retry_after": limit_info.get("retry_after"),
                },
                status_code=429,
                headers={
                    "X-Rate-Limit-Limit": str(limit_info.get("x_rate_limit_limit", 0)),
                    "X-Rate-Limit-Remaining": str(limit_info.get("x_rate_limit_remaining", 0)),
                    "X-Rate-Limit-Reset": str(limit_info.get("x_rate_limit_reset", 0)),
                    "Retry-After": str(limit_info.get("retry_after", 60)),
                },
            )
        
        # Add rate limit headers to successful responses
        response = await call_next(request)
        
        if limit_info and limit_info.get("status_code") != 429:
            response.headers["X-Rate-Limit-Limit"] = str(
                limit_info.get("x_rate_limit_limit", 0)
            )
            response.headers["X-Rate-Limit-Remaining"] = str(
                limit_info.get("x_rate_limit_remaining", 0)
            )
            response.headers["X-Rate-Limit-Reset"] = str(
                limit_info.get("x_rate_limit_reset", 0)
            )
        
        return response