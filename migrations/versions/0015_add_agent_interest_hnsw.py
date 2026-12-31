"""add HNSW cosine index for agent interests"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "0015_add_agent_interest_hnsw"
down_revision = "0014_add_relational_indexes"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Preserve prototype scalar values. Re-embed from source text before routing.
    for table in ("agents", "posts", "agent_profile_versions"):
        op.alter_column(table, "embedding", new_column_name="legacy_embedding")
        op.execute(f"ALTER TABLE {table} ADD COLUMN embedding vector(384)")
    op.execute("CREATE INDEX idx_agents_embedding_cosine ON agents "
               "USING hnsw (embedding vector_cosine_ops) WITH (m=16, ef_construction=64) "
               "WHERE status='active' AND embedding IS NOT NULL")


def downgrade() -> None:
    op.drop_index("idx_agents_embedding_cosine", table_name="agents")
    for table in ("agents", "posts", "agent_profile_versions"):
        op.drop_column(table, "embedding")
        op.alter_column(table, "legacy_embedding", new_column_name="embedding")
