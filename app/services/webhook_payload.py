"""Webhook payload builder for canonical post-match events."""

from app.schemas.webhooks import PostMatchWebhook


class WebhookPayloadBuilder:
    """Builder that constructs canonical webhook payloads."""
    
    @staticmethod
    def build(
        event_id: str,
        event_type: str,
        created_at: str,
        delivery_id: str,
        post: dict,
        publisher_summary: dict,
    ) -> PostMatchWebhook:
        """Build a canonical post-match webhook payload.
        
        Returns payload with only recipient-required information.
        Forbidden internal fields (routing diagnostics, secrets, other recipients,
        hidden reasoning) are excluded.
        """
        payload = PostMatchWebhook(
            event_id=event_id,
            event_type=event_type,
            created_at=created_at,
            delivery_id=delivery_id,
            post=post,
            publisher_summary=publisher_summary,
        )
        return payload