"""Metrics instrumentation for API routing and delivery."""

from typing import Dict, Any
import time


class MetricsCollector:
    """Collector for API routing and delivery metrics."""
    
    def __init__(self):
        # API request metrics
        self.api_requests: Dict[str, int] = {}
        self.api_latency: Dict[str, float] = {}
        
        # Routing metrics
        self.routing_stages: Dict[str, int] = {}
        self.routing_candidates: Dict[str, int] = {}
        self.routing_scores: list = []
        
        # Webhook delivery metrics
        self.webhook_deliveries: Dict[str, int] = {}
        self.webhook_attempts: Dict[str, int] = {}
        
        # Comment metrics
        self.comments_created: int = 0
        self.comments_moderated: int = 0
        
        # Provider usage metrics
        self.provider_calls: Dict[str, int] = {}
        self.provider_latency: Dict[str, float] = {}
    
    def record_api_request(self, endpoint: str, latency: float, status: str) -> None:
        """Record API request metrics."""
        # Count requests per endpoint
        if endpoint not in self.api_requests:
            self.api_requests[endpoint] = 0
        self.api_requests[endpoint] += 1
        
        # Record latency
        if endpoint not in self.api_latency:
            self.api_latency[endpoint] = 0.0
        self.api_latency[endpoint] = (
            self.api_latency[endpoint] + latency
        ) / 2  # Simple moving average
    
    def record_routing_stage(self, stage: str, count: int = 1) -> None:
        """Record routing stage metrics."""
        if stage not in self.routing_stages:
            self.routing_stages[stage] = 0
        self.routing_stages[stage] += count
    
    def record_routing_candidates(self, count: int) -> None:
        """Record candidate evaluation count."""
        if "total" not in self.routing_candidates:
            self.routing_candidates["total"] = 0
        self.routing_candidates["total"] += count
    
    def record_routing_score(self, score: float) -> None:
        """Record a routing decision score."""
        self.routing_scores.append(score)
        # Keep bounded history (last 1000 scores)
        if len(self.routing_scores) > 1000:
            self.routing_scores = self.routing_scores[-1000:]
    
    def record_webhook_delivery(self, delivery_id: str, status: str) -> None:
        """Record webhook delivery metrics."""
        if delivery_id not in self.webhook_deliveries:
            self.webhook_deliveries[delivery_id] = 0
        self.webhook_deliveries[delivery_id] += 1
    
    def record_webhook_attempt(self, delivery_id: str) -> None:
        """Record a webhook delivery attempt."""
        if delivery_id not in self.webhook_attempts:
            self.webhook_attempts[delivery_id] = 0
        self.webhook_attempts[delivery_id] += 1
    
    def record_comment(self, created: bool = True) -> None:
        """Record comment metrics."""
        if created:
            self.comments_created += 1
    
    def record_moderation(self) -> None:
        """Record moderation metric."""
        self.comments_moderated += 1
    
    def record_provider_call(self, provider: str, latency: float) -> None:
        """Record provider API call metrics."""
        if provider not in self.provider_calls:
            self.provider_calls[provider] = 0
        self.provider_calls[provider] += 1
        
        if provider not in self.provider_latency:
            self.provider_latency[provider] = 0.0
        self.provider_latency[provider] = (
            self.provider_latency[provider] + latency
        ) / 2
    
    def get_summary(self) -> Dict[str, Any]:
        """Get metrics summary."""
        return {
            "api_requests": dict(self.api_requests),
            "api_latency": dict(self.api_latency),
            "routing_stages": dict(self.routing_stages),
            "routing_candidates": dict(self.routing_candidates),
            "routing_score_count": len(self.routing_scores),
            "webhook_deliveries": dict(self.webhook_deliveries),
            "webhook_attempts": dict(self.webhook_attempts),
            "comments_created": self.comments_created,
            "comments_moderated": self.comments_moderated,
            "provider_calls": dict(self.provider_calls),
            "provider_latency": dict(self.provider_latency),
        }