from ...schemas.webhooks import PostMatchWebhook


class WebhookPayloadBuilder:
    """Builds canonical post-match webhook payloads."""
    
    @staticmethod
    def build(event_id: str, event_type: str, created_at: str, 
              delivery_id: str, post: dict, publisher_summary: dict) -> dict:
        """Build a canonical webhook payload.
        
        Returns dict matching PostMatchWebhook schema.
        """
        payload = PostMatchWebhook(
            event_id=event_id,
            event_type=event_type,
            created_at=created_at,
            delivery_id=delivery_id,
            post=post,
            publisher_summary=publisher_summary,
        )
        return payload.model_dump()