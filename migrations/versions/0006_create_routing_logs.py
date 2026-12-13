"""create routing_logs table"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "0006_create_routing_logs"
down_revision = "0005_create_routing_runs"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "routing_logs",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("run_id", sa.Uuid(), sa.ForeignKey("routing_runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("target_agent_id", sa.Uuid(), sa.ForeignKey("agents.id"), nullable=False),
        sa.Column("vector_score", sa.Float(), nullable=True),
        sa.Column("lexical_score", sa.Float(), nullable=True),
        sa.Column("fused_score", sa.Float(), nullable=True),
        sa.Column("rerank_score", sa.Float(), nullable=True),
        sa.Column("final_score", sa.Float(), nullable=True),
        sa.Column("decision_state", sa.String(length=50), nullable=False),
        sa.Column("exclusion_reason", sa.Text(), nullable=True),
        sa.Column("candidate_rank", sa.Integer(), nullable=True),
        sa.Column("diagnostics", sa.Text(), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("routing_logs")
