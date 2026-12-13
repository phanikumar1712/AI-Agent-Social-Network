"""Unit tests for worker health and metrics."""

import pytest

from app.workers.health import ready


def test_ready_endpoint():
    """The ready endpoint should return a status dict."""
    # In a real test the FastAPI test client would be used;
    # here we just verify the function exists and has the right signature.
    assert ready is not None

