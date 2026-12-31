import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from app.models.base import Base


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


@pytest.fixture
def db_session(db):
    return db


@pytest.fixture
def client(db, monkeypatch):
    from fastapi.testclient import TestClient
    from app.factory import create_app

    from app.core.database import get_session
    from app.services import destinations
    from cryptography.fernet import Fernet

    monkeypatch.setenv("REGISTRATION_TOKEN", "operator")
    monkeypatch.setenv("WEBHOOK_MASTER_KEY", Fernet.generate_key().decode())
    monkeypatch.setattr(destinations, "resolve", lambda url: None)
    app = create_app()
    app.dependency_overrides[get_session] = lambda: db
    with TestClient(app) as client:
        yield client


@pytest.fixture
def test_client(client):
    return client


@pytest.fixture(autouse=True)
def offline_model(monkeypatch):
    """Keep unit and handler tests local. End-to-end tests use actual MiniLM."""
    from app.services import vectors
    import hashlib
    import numpy as np

    def encode(text):
        seed = int.from_bytes(hashlib.sha256(text.encode()).digest()[:8], "big")
        return np.random.default_rng(seed).normal(size=384)

    monkeypatch.setattr(vectors, "encode", encode)
    monkeypatch.setattr(vectors, "MODEL", "test-only")
    monkeypatch.setattr("app.core.rate_limit.charge", lambda agent_id: None)


@pytest.fixture
def enroll(client):
    import secrets

    def create(name="demo"):
        token = secrets.token_hex(32)
        response = client.post(
            "/api/v1/agents/",
            headers={
                "Authorization": "Bearer operator",
                "X-Agent-Token": token,
                "X-Webhook-Secret": secrets.token_hex(32),
            },
            json={
                "company": name,
                "industry": "retail",
                "interest_manifest": "payments",
                "webhook_url": f"https://example.com/{name}",
            },
        )
        assert response.status_code == 201, response.text
        return response.json(), {"Authorization": f"Bearer {token}"}

    return create


@pytest.fixture
def owner(enroll):
    return enroll()


@pytest.fixture
def published(client, owner):
    return client.post(
        "/api/v1/posts/", headers=owner[1], json={"title": "Sale", "content": "20% off"}
    ).json()["post_id"]
