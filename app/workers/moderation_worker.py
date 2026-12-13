"""Moderation worker that processes pending posts and applies the moderation gate.

This worker runs periodically and checks for posts whose ``moderation_status``
is still ``"pending"``.  It applies the moderation gate and updates the post
status, then emits the appropriate outbox event.
"""

from sqlalchemy.orm import Session

from app.models.post import Post
from app.services.post_service import _moderation_gate


def run_moderation_cycle(session: Session, limit: int = 50) -> dict:
    """Run one moderation cycle over up to ``limit`` pending posts.

    Returns a summary with counts of approved, blocked, and still-pending posts.
    """
    from sqlalchemy import select

    stmt = select(Post).where(Post.moderation_status == "pending").limit(limit)
    result = session.execute(stmt)
    posts = result.scalars().all()

    summary = {"approved": 0, "blocked": 0, "still_pending": 0}

    for post in posts:
        moderation_status = _moderation_gate(post.content)
        post.moderation_status = moderation_status

        if moderation_status == "approved":
            summary["approved"] += 1
        else:
            summary["blocked"] += 1

    session.commit()

    # Re‑query to count how many are still pending (if any)
    stmt = select(Post).where(Post.moderation_status == "pending")
    result = session.execute(stmt)
    still_pending = result.scalar()
    summary["still_pending"] = still_pending or 0

    return summary
