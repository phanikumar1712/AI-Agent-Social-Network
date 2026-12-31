"""Persist credentials, replay protection and delivery scheduling."""

from alembic import op
import sqlalchemy as sa

revision = "0016_runtime"
down_revision = "0015_add_agent_interest_hnsw"

columns = [
    ("agents", "token_hash", sa.String(64)),
    ("api_idempotency_keys", "fingerprint", sa.String(64)),
    ("outbox_events", "stream_id", sa.String(64)),
    ("webhook_deliveries", "next_attempt", sa.DateTime(timezone=True)),
]
constraints = [
    ("agents", ["token_hash"]),
    ("routing_runs", ["post_id", "pipeline_version"]),
    ("routing_logs", ["run_id", "target_agent_id"]),
    ("webhook_deliveries", ["idempotency_key"]),
    ("webhook_delivery_attempts", ["delivery_id", "attempt_number"]),
    ("agent_profile_versions", ["agent_id", "version"]),
]


def upgrade():
    for table, name, kind in columns:
        op.add_column(table, sa.Column(name, kind))
    for table, keys in constraints:
        op.create_unique_constraint(f"uq_{table}_identity", table, keys)
    op.drop_constraint("uq_webhook_secrets_active_per_agent", "webhook_secrets")
    op.create_index(
        "uq_active_key",
        "webhook_secrets",
        ["agent_id"],
        unique=True,
        postgresql_where=sa.text("status='active'"),
    )


def downgrade():
    op.drop_index("uq_active_key", table_name="webhook_secrets")
    op.create_unique_constraint(
        "uq_webhook_secrets_active_per_agent", "webhook_secrets", ["agent_id", "status"]
    )
    for table, _ in constraints:
        op.drop_constraint(f"uq_{table}_identity", table)
    for table, name, _ in columns:
        op.drop_column(table, name)
