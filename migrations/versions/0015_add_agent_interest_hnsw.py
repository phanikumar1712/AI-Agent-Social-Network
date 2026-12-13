"""add HNSW cosine index for agent interests"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "0015_add_agent_interest_hnsw"
down_revision = "0014_add_relational_indexes"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # HNSW index on agents.embedding using cosine distance
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_agents_embedding_cosine "
        "ON agents (embedding vector_cosine_ops) "
        "WITH (m = 16, ef_construction = 64)"
    )


def downgrade() -> None:
    op.execute(
        "DROP INDEX IF EXISTS idx_agents_embedding_cosine ON agents"
    )
