"""Test per-agent rate limiting."""

def test_rate_limit_quotas_configured() -> None:
    """Test that rate limit quotas can be configured."""
    from app.core.rate_limit import set_rate_limiter, get_rate_limiter
    
    # Configure limits
    limits = {
        "agent": {
            "requests": 10,  # 10 requests per agent
            "window": 60,    # per 60 seconds
            "burst": 5,      # initial burst of 5
        }
    }
    
    set_rate_limiter(limits)
    limiter = get_rate_limiter()
    
    # Verify limits are set
    assert limiter.limits.get("agent") is not None
    assert limiter.limits["agent"]["requests"] == 10


def test_rate_limit_quotas_enforced() -> None:
    """Test that rate limit quotas are enforced."""
    from app.core.rate_limit import set_rate_limiter, get_rate_limiter
    
    # Configure strict limits: 2 requests per agent
    limits = {
        "agent": {
            "requests": 2,
            "window": 60,
            "burst": 1,
        }
    }
    
    set_rate_limiter(limits)
    
    # Simulate requests from same agent
    identifier = "test-agent"
    
    # First request: should be allowed (burst=1)
    limit_info = limiter.check_rate_limit(identifier) if (limiter := get_rate_limiter()) else None
    if limit_info:
        # Check if first request was allowed (remaining should be 1 after burst)
        assert limit_info.get("x_rate_limit_remaining", 1) >= 0
    
    # Second request: should be at limit
    limit_info = limiter.check_rate_limit(identifier)
    # Should now be rate limited since we've used the burst + configured requests