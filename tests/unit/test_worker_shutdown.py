"""Test worker graceful shutdown."""

import signal
from app.workers.lifecycle import WorkerLifecycle


def test_worker_lifecycle_setup():
    """Test that WorkerLifecycle can set up signal handlers."""
    lifecycle = WorkerLifecycle()
    lifecycle.setup_signal_handlers()
    assert lifecycle.should_shutdown() is False


def test_worker_signal_handling():
    """Test that WorkerLifecycle responds to shutdown signals."""
    lifecycle = WorkerLifecycle()
    lifecycle.setup_signal_handlers()
    # Simulate receiving SIGTERM
    lifecycle._handle_signal(signal.SIGTERM, None)
    assert lifecycle.should_shutdown() is True