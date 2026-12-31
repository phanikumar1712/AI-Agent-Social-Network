import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from app.models.base import Base


@pytest.fixture
def db():
    engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


@pytest.fixture
def db_session(db):
    return db


@pytest.fixture
def client():
    from fastapi.testclient import TestClient
    from app.factory import create_app
    with TestClient(create_app()) as client:
        yield client


@pytest.fixture
def test_client(client):
    return client
