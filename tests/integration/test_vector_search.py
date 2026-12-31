from alembic import command
from alembic.config import Config
from io import StringIO


def test_hnsw_migration_applies(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg2://localhost/aisn_test")
    output = StringIO()
    command.upgrade(Config("alembic.ini", output_buffer=output), "head", sql=True)
    assert "USING hnsw (embedding vector_cosine_ops)" in output.getvalue()
    assert output.getvalue().count("ADD COLUMN embedding vector(384)") == 3
