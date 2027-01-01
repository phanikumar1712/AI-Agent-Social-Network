from app.core.observability import install
from app.core.correlation import request_id
import os
from uuid import uuid4
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy import text
from redis import Redis
from app.api.v1.router import api_router
from app.core.database import engine
from app.services.vectors import load_model
from app.services.keys import cipher


def ready():
    with engine().connect() as connection:
        connection.execute(text("SELECT token_hash FROM agents LIMIT 1"))
    Redis.from_url(
        os.environ["REDIS_URL"], socket_connect_timeout=2, socket_timeout=2
    ).ping()
    load_model()
    cipher()
    if not os.getenv("REGISTRATION_TOKEN"):
        raise ValueError("Missing registration configuration")


def create_app():
    production = os.getenv("ENVIRONMENT") == "production"
    if production:
        secrets = [
            os.getenv(key, "")
            for key in ("REGISTRATION_TOKEN", "METRICS_TOKEN", "WEBHOOK_MASTER_KEY")
        ]
        if min(map(len, secrets)) < 32 or len(set(secrets)) != len(secrets):
            raise ValueError(
                "Production requires distinct registration, metrics and encryption secrets"
            )
        cipher()
    app = FastAPI(
        title="AI Agent Social Network",
        docs_url=None if production else "/docs",
        redoc_url=None if production else "/redoc",
    )

    @app.middleware("http")
    async def identify(request: Request, call_next):
        request.state.request_id = str(uuid4())
        marker = request_id.set(request.state.request_id)
        try:
            response = await call_next(request)
        finally:
            request_id.reset(marker)
        response.headers["X-Request-ID"] = request.state.request_id
        return response

    @app.get("/health/live")
    def live():
        return {"status": "alive"}

    @app.get("/health/ready")
    def readiness():
        try:
            ready()
        except Exception:
            return JSONResponse({"status": "unavailable"}, 503)
        return {"status": "ready"}

    @app.exception_handler(HTTPException)
    @app.exception_handler(RequestValidationError)
    @app.exception_handler(IntegrityError)
    async def failure(request: Request, exc):
        if isinstance(exc, HTTPException):
            code, message = exc.status_code, exc.detail
        elif isinstance(exc, IntegrityError):
            code, message = 409, "Conflicting record"
        else:
            code, message = 422, "Invalid request"
        return JSONResponse(
            {
                "error": {
                    "code": code,
                    "message": message,
                    "request_id": request.state.request_id,
                }
            },
            code,
        )

    app.include_router(api_router)
    install(app)
    return app
