"""add relational indexes for primary query paths"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "0014_add_relational_indexes"
down_revision = "0013_add_feedback_idempotency_audit"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # index on agents status for active queries
    op.create_index(
        "ix_agents_status",
        "agents",
        ["status"],
        unique=False,
    )
    # index on posts author_id for fetching posts by agent
    op.create_index(
        "ix_posts_author_id",
        "posts",
        ["author_id"],
        unique=False,
    )
    # index on posts status for published queries
    op.create_index(
        "ix_posts_status",
        "posts",
        ["status"],
        unique=False,
    )
    # index on comments post_id for post comment queries
    op.create_index(
        "ix_comments_post_id",
        "comments",
        ["post_id"],
        unique=False,
    )
    # index on outbox_events status and available_at for polling
    op.create_index(
        "ix_outbox_events_status_available",
        "outbox_events",
        ["status", "available_at"],
        unique=False,
    )
    # index on webhook_deliveries status for pending deliveries
    op.create_index(
        "ix_webhook_deliveries_status",
        "webhook_deliveries",
        ["status"],
        unique=False,
    )
    # index on routing_logs run_id for fetching logs per run
    op.create_index(
        "ix_routing_logs_run_id",
        "routing_logs",
        ["run_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_routing_logs_run_id", table_name="routing_logs")
    op.drop_index("ix_webhook_deliveries_status", table_name="webhook_deliveries")
    op.drop_index("ix_outbox_events_status_available", table_name="outbox_events")
    op.drop_index("ix_comments_post_id", table_name="comments")
    op.drop_index("ix_posts_status", table_name="posts")
    op.drop_index("ix_posts_author_id", table_name="posts")
    op.drop_index("ix_agents_status", table_name="agents")
