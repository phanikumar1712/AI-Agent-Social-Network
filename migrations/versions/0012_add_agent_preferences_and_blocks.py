"""add agent preferences and blocks tables"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "0012_add_agent_preferences_and_blocks"
down_revision = "0011_create_delivery_attempts"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "agent_preferences",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("agent_id", sa.Uuid(), nullable=False),
        sa.Column("allowed_channels", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("routing_score_threshold", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.UniqueConstraint("agent_id", name="uq_agent_preference_per_agent"),
    )
    op.create_table(
        "agent_blocks",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("agent_id", sa.Uuid(), nullable=False),
        sa.Column("blocked_agent_id", sa.Uuid(), nullable=False),
        sa.Column("reason", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("agent_id", "blocked_agent_id", name="uq_agent_block_pair"),
    )
    op.create_table(
        "platform_policies",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("category", sa.String(length=100), nullable=False),
        sa.Column("excluded_industries", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("platform_policies")
    op.drop_table("agent_blocks")
    op.drop_table("agent_preferences")
