import signal
import sys
import os


class WorkerLifecycle:
    """Manage worker process lifecycle and graceful shutdown."""
    
    def __init__(self):
        self._shutdown = False
    
    def setup_signal_handlers(self):
        """Setup SIGTERM/SIGINT handlers for graceful shutdown."""
        signal.signal(signal.SIGTERM, self._handle_signal)
        signal.signal(signal.SIGINT, self._handle_signal)
    
    def _handle_signal(self, signum, frame):
        """Handle shutdown signal."""
        self._shutdown = True
    
    def should_shutdown(self) -> bool:
        """Check if shutdown has been requested."""
        return self._shutdown