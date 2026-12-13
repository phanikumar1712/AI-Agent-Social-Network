"""Initialize the database with required extensions."""

import subprocess
import sys


def main() -> None:
    """Run database initialization steps."""
    # Create pgvector extension
    result = subprocess.run(
        ["psql", "-c", "CREATE EXTENSION IF NOT EXISTS pgvector;"],
        capture_output=True,
        text=True,
    )
    print(result.stdout)
    print(result.stderr)
    
    # Apply alembic migrations
    result = subprocess.run(
        ["alembic", "upgrade", "head"],
        capture_output=True,
        text=True,
    )
    print(result.stdout)
    print(result.stderr)


if __name__ == "__main__":
    main()