"""Worker lifecycle management with signal-aware shutdown."""

import signal
import sys
import click
from typing import Optional


class WorkerLifecycle:
    """Manager for worker lifecycle with signal handling."""
    
    def __init__(self):
        self._shutdown_requested = False
        self._original_handlers = {}
    
    def setup_signal_handlers(self) -> None:
        """Setup SIGTERM and SIGINT handlers for graceful shutdown."""
        self._original_handlers[signal.SIGTERM] = signal.getsignal(signal.SIGTERM)
        self._original_handlers[signal.SIGINT] = signal.getsignal(signal.SIGINT)
        
        signal.signal(signal.SIGTERM, self._handle_signal)
        signal.signal(signal.SIGINT, self._handle_signal)
    
    def _handle_signal(self, signum: int, frame) -> None:
        """Handle shutdown signals."""
        self._shutdown_requested = True
        click.echo(f"Received signal {signum}, initiating graceful shutdown...")
    
    def should_shutdown(self) -> bool:
        """Check if shutdown has been requested."""
        return self._shutdown_requested
    
    def cleanup(self) -> None:
        """Restore original signal handlers and perform cleanup."""
        signal.signal(signal.SIGTERM, self._original_handlers.get(signal.SIGTERM, signal.SIG_DFL))
        signal.signal(signal.SIGINT, self._original_handlers.get(signal.SIGINT, signal.SIG_DFL))
        click.echo("Lifecycle cleanup complete.")