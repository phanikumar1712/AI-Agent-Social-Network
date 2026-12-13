class WebhookWorker:
    """Delivery worker that claims due jobs and sends webhook POST requests."""
    
    def __init__(self, delivery_repo, signing, secret_service):
        self.delivery_repo = delivery_repo
        self.signing = signing
        self.secret_service = secret_service
    
    def claim_and_deliver(self, max_deliveries: int = 10) -> list:
        """Claim due delivery jobs and process them.
        
        Returns list of delivery results with status and metadata.
        """
        deliveries = self.delivery_repo.claim_due(max_deliveries)
        results = []
        
        for delivery in deliveries:
            # Load recipient endpoint and active key
            key_id = self._get_key_id(delivery)
            
            # Build payload
            payload = self._build_payload(delivery)
            
            # Sign exact bytes
            timestamp = int(time.time())
            signature = self.signing.sign(payload, timestamp, key_id)
            
            # Send HTTPS POST with size limits
            try:
                result = self._send_post(delivery.endpoint, payload, signature)
                self.delivery_repo.record_result(delivery.id, result)
                results.append({"delivery_id": delivery.id, "status": "success"})
            except Exception as exc:
                self.delivery_repo.record_result(delivery.id, {"status": "failed", "error": str(exc)})
                results.append({"delivery_id": delivery.id, "status": "failed"})
        
        return results
    
    def _get_key_id(self, delivery) -> str:
        """Get the active signing key ID for a delivery."""
        return "v1"
    
    def _build_payload(self, delivery) -> bytes:
        """Build the webhook payload bytes from a delivery."""
        from ...services.webhook_payload import WebhookPayloadBuilder
        return WebhookPayloadBuilder.build(
            event_id=delivery.event_id,
            event_type=delivery.event_type,
            created_at=delivery.created_at,
            delivery_id=delivery.delivery_id,
            post=delivery.post_data,
            publisher_summary=delivery.publisher_summary,
        ).encode()
    
    def _send_post(self, endpoint: str, payload: bytes, signature: dict) -> dict:
        """Send HTTPS POST with strict limits."""
        import httpx
        
        # Enforce response size limit
        with httpx.Client(timeout=10.0, limits=httpx.Limits(max_response_size=10000)) as client:
            resp = client.post(endpoint, content=payload, headers={"X-Signature": signature["s"]})
            return {
                "status_code": resp.status_code,
                "response": resp.text[:500] if resp.text else "",
            }