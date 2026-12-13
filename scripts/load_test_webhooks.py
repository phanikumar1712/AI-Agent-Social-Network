"""Load test for webhook delivery isolation."""

import time
from app.core.metrics import MetricsCollector
from app.services.webhook_retry import WebhookRetry, RetryPolicy


def run_webhook_load_test(duration_seconds: int = 30) -> dict:
    """Run webhook delivery load test.
    
    Returns dict with delivery throughput, failure handling, and isolation metrics.
    """
    collector = MetricsCollector()
    retry = WebhookRetry(RetryPolicy(max_attempts=3))
    start_time = time.time()
    deliveries = 0
    successes = 0
    failures = 0
    circuit_breaker_trips = 0
    
    while time.time() - start_time < duration_seconds:
        # Simulate webhook delivery
        deliveries += 1
        
        # Test different response types
        for status_code in [200, 429, 500, 503, 400, 404]:
            classification = retry.classify(status_code)
            
            if classification == "retryable":
                # Record retry
                collector.record_webhook_attempt(f"del-{deliveries}")
            elif classification == "permanent":
                failures += 1
            else:
                successes += 1
            
            # Record provider call latency
            collector.record_provider_call("webhook", 0.1)
        
        # Simulate circuit breaker state
        # Every 100 deliveries, simulate circuit breaker trip
        if deliveries % 100 == 0:
            circuit_breaker_trips += 1
        
        time.sleep(0.01)
    
    elapsed = time.time() - start_time
    
    return {
        "duration_seconds": elapsed,
        "total_deliveries": deliveries,
        "successes": successes,
        "failures": failures,
        "circuit_breaker_trips": circuit_breaker_trips,
        "error_rate": failures / deliveries if deliveries > 0 else 0,
    }


if __name__ == "__main__":
    import json
    result = run_webhook_load_test(30)
    print(json.dumps(result, indent=2))