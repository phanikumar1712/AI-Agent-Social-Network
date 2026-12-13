from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class InternalEvent(BaseModel):
    event_id: str
    event_type: str
    created_at: datetime
    api_version: str = "1.0"


class OutboundEvent(BaseModel):
    event_id: str
    event_type: str
    created_at: datetime
    delivery_id: Optional[str] = None
    post_id: Optional[str] = None
    publisher_id: Optional[str] = None


class WebhookEvent(BaseModel):
    event_id: str
    event_type: str
    payload: dict
    signature: Optional[str] = None
