"""Test metrics instrumentation."""

def test_metrics_collector_record_api_request() -> None:
    """Test that API request metrics are recorded."""
    from app.core.metrics import MetricsCollector
    
    collector = MetricsCollector()
    
    # Record an API request
    collector.record_api_request("/api/v1/posts/", 0.123, "200")
    
    # Verify metrics were recorded
    summary = collector.get_summary()
    assert "/api/v1/posts/" in summary["api_requests"]
    assert "/api/v1/posts/" in summary["api_latency"]
    assert summary["api_requests"]["/api/v1/posts/"] == 1


def test_metrics_collector_record_routing_stage() -> None:
    """Test that routing stage metrics are recorded."""
    from app.core.metrics import MetricsCollector
    
    collector = MetricsCollector()
    
    # Record routing stages
    collector.record_routing_stage("eligibility", 10)
    collector.record_routing_stage("candidate_fusion", 5)
    
    # Verify
    summary = collector.get_summary()
    assert "eligibility" in summary["routing_stages"]
    assert "candidate_fusion" in summary["routing_stages"]
    assert summary["routing_stages"]["eligibility"] == 10
    assert summary["routing_stages"]["candidate_fusion"] == 5


def test_metrics_collector_record_routing_candidates() -> None:
    """Test that routing candidate count is recorded."""
    from app.core.metrics import MetricsCollector
    
    collector = MetricsCollector()
    
    # Record candidate evaluations
    collector.record_routing_candidates(20)
    collector.record_routing_candidates(15)
    
    # Verify
    summary = collector.get_summary()
    assert summary["routing_candidates"]["total"] == 35


def test_metrics_collector_record_routing_score() -> None:
    """Test that routing scores are recorded."""
    from app.core.metrics import MetricsCollector
    
    collector = MetricsCollector()
    
    # Record some scores
    collector.record_routing_score(0.85)
    collector.record_routing_score(0.92)
    collector.record_routing_score(0.78)
    
    # Verify
    summary = collector.get_summary()
    assert summary["routing_score_count"] == 3


def test_metrics_collector_record_webhook_delivery() -> None:
    """Test that webhook delivery metrics are recorded."""
    from app.core.metrics import MetricsCollector
    
    collector = MetricsCollector()
    
    # Record deliveries
    collector.record_webhook_delivery("del-1", "success")
    collector.record_webhook_delivery("del-2", "success")
    collector.record_webhook_delivery("del-1", "retry")
    
    # Verify
    summary = collector.get_summary()
    assert summary["webhook_deliveries"]["del-1"] == 2
    assert summary["webhook_deliveries"]["del-2"] == 1


def test_metrics_collector_record_comment() -> None:
    """Test that comment metrics are recorded."""
    from app.core.metrics import MetricsCollector

    collector = MetricsCollector()

    # Record comments
    collector.record_comment(True)
    collector.record_comment(True)

    # Verify
    summary = collector.get_summary()
    assert summary["comments_created"] == 2



def test_metrics_collector_record_provider_call() -> None:
    """Test that provider call metrics are recorded."""
    from app.core.metrics import MetricsCollector
    
    collector = MetricsCollector()
    
    # Record provider calls
    collector.record_provider_call("hf", 0.45)
    collector.record_provider_call("hf", 0.52)
    collector.record_provider_call("openai", 0.12)
    
    # Verify
    summary = collector.get_summary()
    assert summary["provider_calls"]["hf"] == 2
    assert summary["provider_calls"]["openai"] == 1
    assert summary["provider_latency"]["hf"] > 0