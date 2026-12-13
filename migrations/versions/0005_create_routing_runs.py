"""create routing_runs table"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "0005_create_routing_runs"
down_revision = "0004_create_comments"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "routing_runs",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("post_id", sa.Uuid(), sa.ForeignKey("posts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("pipeline_version", sa.String(length=50), nullable=False),
        sa.Column("embedding_model", sa.String(length=100), nullable=True),
        sa.Column("reranker_model", sa.String(length=100), nullable=True),
        sa.Column("threshold", sa.Float(), nullable=False),
        sa.Column("candidate_count", sa.Integer(), nullable=False),
        sa.Column("recipient_cap", sa.Integer(), nullable=False),
        sa.Column("filter_summary", sa.Text(), nullable=True),
        sa.Column("state", sa.String(length=50), nullable=False, server_default="pending"),
        sa.Column("started_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error_details", sa.Text(), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("routing_runs")
