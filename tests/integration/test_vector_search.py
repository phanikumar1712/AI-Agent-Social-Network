"""Test that the HNSW cosine index migration can be applied."""

def test_hnsw_migration_applies():
    from alembic import command
    from alembic.config import Config

    config = Config("alembic.ini")
    # upgrade one step
    command.upgrade(config, "0015_add_agent_interest_hnsw")
