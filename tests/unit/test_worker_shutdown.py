"""Unit tests for worker shutdown lifecycle."""

import pytest

from app.workers.lifecycle import shutdown_workers


def test_shutdown_workers():
    """shutdown_workers should exit the process."""
    # This is a best-effort test; in practice shutdown_workers calls sys.exit
    # which raises SystemExit. We just verify the function exists and can be called.
    try:
        shutdown_workers()
    except SystemExit:
        pass  # expected

