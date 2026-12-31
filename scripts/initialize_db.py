"""Apply migrations, including the vector extension, using DATABASE_URL."""

from alembic import command
from alembic.config import Config

if __name__ == "__main__":
    command.upgrade(Config("alembic.ini"), "head")
