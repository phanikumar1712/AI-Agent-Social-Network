from datetime import datetime, timezone, timedelta
from sqlalchemy import select, or_, and_
from app.models import OutboxEvent


def claim(db):
    """Row lock lasts through XADD. A crash rolls back the claim."""
    now = datetime.now(timezone.utc)
    query = (
        select(OutboxEvent)
        .where(
            OutboxEvent.event_type == "post.published",
            or_(
                and_(OutboxEvent.status == "pending", OutboxEvent.available_at <= now),
                and_(
                    OutboxEvent.status == "processing",
                    OutboxEvent.leased_at < now - timedelta(minutes=2),
                ),
            ),
        )
        .order_by(OutboxEvent.available_at)
        .limit(1)
        .with_for_update(skip_locked=True)
    )
    return db.scalar(query)
