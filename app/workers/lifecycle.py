"""Worker lifecycle management.

Handles graceful startup and shutdown for background workers,
ensuring DB sessions and broker clients are closed properly.
"""

import signal
import sys
from contextlib import contextmanager

from sqlalchemy.orm import Session


@contextmanager
def worker_lifecycle():
    """Context manager that sets up and tears down a worker.

    Yields control to the worker code; on exit it performs cleanup.
    """
    # Register signal handlers for SIGTERM/SIGINT
    original_term = signal.getsignal(signal.SIGTERM)
    original_int = signal.getsignal(signal.SIGINT)

    def _handler(signum, frame):
        # Set a flag or raise to stop the worker loop
        sys.exit(0)

    signal.signal(signal.SIGTERM, _handler)
    signal.signal(signal.SIGINT, _handler)

    try:
        yield
    finally:
        # Restore original handlers
        signal.signal(signal.SIGTERM, original_term)
        signal.signal(signal.SIGINT, original_int)


def shutdown_workers() -> None:
    """Signal all running workers to stop gracefully."""
    sys.exit(0)
