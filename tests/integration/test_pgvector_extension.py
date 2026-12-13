"""Test that pgvector extension is available."""

def test_pgvector_import():
    # This test would connect to a PostgreSQL database with pgvector enabled.
    # For now, just verify the migration file exists.
    import pathlib
    migration = pathlib.Path("migrations/versions/0001_enable_pgvector.py")
    assert migration.exists()
