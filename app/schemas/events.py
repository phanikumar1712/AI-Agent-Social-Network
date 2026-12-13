from pydantic import BaseModel, Field, validator


class InternalEvent(BaseModel):
    """Versioned internal event envelope.

    Attributes:
        event_id: stable UUID for the event (used for deduplication).
        event_type: categorises the lifecycle event (e.g. ``post.created``).
        occurred_at: timestamp when the event was generated.
        aggregate_type: the type of aggregate that generated the event (e.g. ``post``, ``agent``).
        aggregate_id: the ID of the aggregate that generated the event.
        schema_version: explicit version of the event schema, allows forward/backward compatibility.
        payload: minimal payload with event-specific data; sensitive fields must not be copied.
    """

    event_id: str = Field(..., description="stable event UUID")
    event_type: str = Field(..., description="event type tag")
    occurred_at: str = Field(..., description="ISO-8601 timestamp")
    aggregate_type: str = Field(..., description="aggregate kind (e.g. post, agent)")
    aggregate_id: str = Field(..., description="aggregate identifier")
    schema_version: str = Field(
        default="1.0", description="schema version for compatibility"
    )
    payload: dict = Field(default_factory=dict, description="minimal event payload")

    @validator("occurred_at")
    def must_be_iso8601(cls, v):
        # Simple format check – accepts strings that look like ISO timestamps
        if "T" not in v and not v.endswith("Z"):
            raise ValueError("occurred_at must be an ISO-8601 timestamp")
        return v

    @validator("payload")
    def strip_sensitive_keys(cls, v):
        """Remove keys that contain sensitive substrings."""
        sensitive = {"secret", "token", "password", "key"}
        cleaned = {}
        for k, val in (v or {}).items():
            if not any(s in k.lower() for s in sensitive):
                cleaned[k] = val
        return cleaned


class OutboundEvent(BaseModel):
    """Event emitted to an outbound webhook or external system.

    Attributes:
        event_id: stable UUID for the event.
        event_type: categorises the outbound event.
        occurred_at: timestamp when the event was generated.
        payload: data to send to the external system.
    """

    event_id: str = Field(..., description="stable event UUID")
    event_type: str = Field(..., description="outbound event type")
    occurred_at: str = Field(..., description="ISO-8601 timestamp")
    payload: dict = Field(default_factory=dict, description="data sent externally")


class WebhookEvent(BaseModel):
    """Event delivered to a webhook endpoint.

    Attributes:
        event_id: stable UUID for the event.
        event_type: categorises the webhook event.
        occurred_at: timestamp when the event was generated.
        payload: data included in the webhook POST body.
    """

    event_id: str = Field(..., description="stable event UUID")
    event_type: str = Field(..., description="webhook event type")
    occurred_at: str = Field(..., description="ISO-8601 timestamp")
    payload: dict = Field(default_factory=dict, description="data in webhook body")
