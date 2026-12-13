from pydantic import BaseModel, Field


class PostMatchWebhook(BaseModel):
    """v1 post.match_found webhook envelope.
    
    Sends only recipient-required information; keeps routing diagnostics,
    other recipients, secrets, and hidden model reasoning private.
    """
    event_id: str = Field(..., description="Unique event identifier")
    event_type: str = Field(..., description="Type of lifecycle event")
    created_at: str = Field(..., description="ISO-8601 timestamp")
    delivery_id: str = Field(..., description="Stable delivery identifier")
    api_version: str = Field(default="1.0", description="API version")
    post: dict = Field(..., description="Post data relevant to the recipient")
    publisher_summary: dict = Field(..., description="Publisher information summary")