import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.models.base import Base
from app.models import agent, post, comment, agent_profile_version

from sqlalchemy import create_engine
from sqlalchemy.orm import Session


@pytest.fixture(scope="session")
def db():
    """Create an in-memory SQLite database for tests."""
    engine = create_engine("sqlite:///")
    Base.metadata.create_all(engine)
    session = Session(bind=engine)
    yield session
    session.close()
    Base.metadata.drop_all(engine)


@pytest.fixture(scope="session")
def client():
    from fastapi.testclient import TestClient
    from app.factory import create_app
    app = create_app()
    return TestClient(app)
