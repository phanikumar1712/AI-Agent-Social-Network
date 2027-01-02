"""Retain the routing record required by delivery history and retries."""

from alembic import op

revision = "0017_delivery_history"
down_revision = "0016_runtime"


def _reference(action):
    name = "webhook_deliveries_routing_log_id_fkey"
    op.drop_constraint(name, "webhook_deliveries", type_="foreignkey")
    op.create_foreign_key(
        name, "webhook_deliveries", "routing_logs", ["routing_log_id"], ["id"],
        ondelete=action,
    )


def upgrade():
    _reference("RESTRICT")


def downgrade():
    _reference("SET NULL")
