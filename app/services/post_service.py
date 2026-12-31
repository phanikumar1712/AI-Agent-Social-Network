from app.core.correlation import request_id
from datetime import datetime, timezone
from app.models.post import Post
from app.models.outbox_event import OutboxEvent
from app.repositories.posts import create_post
from app.schemas.posts import PostCreate
from app.services.moderation_service import ModerationService
from app.services.vectors import embed


def get_post_by_id(session, post_id):
    return session.get(Post, post_id)


def create_post_with_outbox(session, payload, author_id):
    """The caller owns the transaction, including idempotency and audit records."""
    data = PostCreate.model_validate(payload)
    text = f"{data.title} {data.content}"
    decision = ModerationService().evaluate_content(text)
    post = create_post(
        session,
        author_id,
        data.title,
        data.content,
        data.expires_at,
        status="published" if decision == "allow" else "held",
    )
    post.moderation_status = {
        "allow": "approved",
        "block": "blocked",
        "review": "review",
    }[decision]
    if decision == "allow":
        embed(post, text)
        post.published_at = datetime.now(timezone.utc)
        session.add(
            OutboxEvent(
                id=post.id,
                aggregate_id=post.id,
                event_type="post.published",
                payload={
                    "request_id": request_id.get(),
                    "post_id": post.id,
                    "author_id": str(author_id),
                },
            )
        )
    session.flush()
    return post
