"""Boolean interface to the same destination policy used during delivery."""

from fastapi import HTTPException

from app.services.destinations import resolve


class WebhookURLService:
    def validate_url(self, url: str) -> bool:
        try:
            resolve(url)
        except HTTPException:
            return False
        return True
