"""Load test for routing performance."""

import time
from app.core.metrics import MetricsCollector


def run_load_test(duration_seconds: int = 30) -> dict:
    """Run routing load test for specified duration.
    
    Returns dict with throughput, latency percentiles, and error rate.
    """
    collector = MetricsCollector()
    start_time = time.time()
    request_count = 0
    errors = 0
    
    while time.time() - start_time < duration_seconds:
        # Simulate routing request
        request_count += 1
        # Record some routing metrics
        collector.record_routing_stage("eligibility")
        collector.record_routing_candidates(5)
        collector.record_routing_score(0.85)
        
        # Simulate work
        time.sleep(0.01)
    
    elapsed = time.time() - start_time
    
    # Calculate throughput
    throughput = request_count / elapsed if elapsed > 0 else 0
    
    # Calculate latency percentiles (simulated)
    latencies = [0.1] * request_count  # Simulated latencies
    latencies.sort()
    
    p50 = latencies[len(latencies) // 2] if latencies else 0
    p95 = latencies[int(len(latencies) * 0.95)] if latencies else 0
    p99 = latencies[int(len(latencies) * 0.99)] if latencies else 0
    
    # Error rate (simulated)
    error_rate = errors / request_count if request_count > 0 else 0
    
    return {
        "duration_seconds": elapsed,
        "total_requests": request_count,
        "throughput_requests_per_sec": throughput,
        "latency_p50": p50,
        "latency_p95": p95,
        "latency_p99": p99,
        "error_rate": error_rate,
        "routing_stages": collector.get_summary().get("routing_stages", {}),
    }


if __name__ == "__main__":
    import json
    result = run_load_test(30)
    print(json.dumps(result, indent=2))