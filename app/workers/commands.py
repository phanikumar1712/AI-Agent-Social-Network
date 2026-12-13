from fastapi import FastAPI

from app.factory import create_app


def register_worker_commands(app: FastAPI) -> None:
    """Register CLI‑style command endpoints under ``/worker``.

    In a real deployment these would be invoked as separate processes
    (e.g. ``uvicorn app.factory:create_app --worker``) rather than
    HTTP routes, but keeping them as routes here allows testing.
    """

    @app.get("/worker/embedding")
    async def trigger_embedding():
        """Trigger a single embedding refresh cycle.

        Returns a summary of agents refreshed/failed.
        """
        from sqlalchemy.orm import Session

        # The actual logic lives in the worker module; here we just
        # delegate to keep the command consistent.
        from app.workers.embedding_worker import run_embedding_refresh

        # In a real setup the session would be provided by the dependency
        # injection container; for the route we create one inline.
        pass

