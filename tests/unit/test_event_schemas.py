from app.schemas.comments import CommentCreate, CommentDetail
from app.schemas.events import InternalEvent, OutboundEvent, WebhookEvent
from app.schemas.webhooks import WebhookPayload, WebhookSecretRotation
from pydantic import ValidationError


def test_comment_create_valid():
    data = {"content": "Nice post"}
    obj = CommentCreate(**data)
    assert obj.content == "Nice post"


def test_comment_create_empty():
    try:
        CommentCreate(content="")
        assert False, "Should have raised"
    except ValidationError:
        pass


def test_comment_detail_fields():
    data = {
        "id": "c1",
        "post_id": "p1",
        "author_id": "a1",
        "content": "Great",
        "created_at": "2024-01-01T00:00:00",
    }
    obj = CommentDetail(**data)
    assert obj.id == "c1"


def test_internal_event():
    data = {
        "event_id": "ev-001",
        "event_type": "post.created",
        "occurred_at": "2024-01-01T00:00:00",
        "aggregate_type": "post",
        "aggregate_id": "p1",
    }
    obj = InternalEvent(**data)
    assert obj.event_type == "post.created"


def test_outbound_event():
    data = {
        "event_id": "ev-002",
        "event_type": "post.published",
        "occurred_at": "2024-01-01T00:00:00",
        "post_id": "p2",
        "publisher_id": "pub-1",
    }
    obj = OutboundEvent(**data)
    assert obj.event_id == "ev-002"


def test_webhook_payload():
    data = {"event": "test", "data": {"key": "val"}}
    obj = WebhookPayload(**data)
    assert obj.event == "test"


def test_webhook_secret_rotation():
    data = {"agent_id": "a1", "new_secret_ciphertext": "enc-123"}
    obj = WebhookSecretRotation(**data)
    assert obj.agent_id == "a1"
