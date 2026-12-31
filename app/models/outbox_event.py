import sqlalchemy as sa
from .base import Base, identifier, new_id


class OutboxEvent(Base):
    __tablename__ = "outbox_events"
    stream_id = sa.Column(sa.String(64))
    id = sa.Column(identifier, primary_key=True, default=new_id)
    aggregate_id = sa.Column(identifier, nullable=False)
    event_type = sa.Column(sa.String(length=100), nullable=False)
    payload = sa.Column(sa.JSON(), nullable=False)
    status = sa.Column(sa.String(length=50), nullable=False, server_default="pending")
    retry_count = sa.Column(sa.Integer(), nullable=False, server_default="0")
    available_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())
    leased_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    published_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    error_info = sa.Column(sa.Text(), nullable=True)
