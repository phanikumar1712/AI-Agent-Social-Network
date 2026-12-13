import pytest

@pytest.fixture(scope="session")
def client():
    from fastapi.testclient import TestClient
    from app.factory import create_app
    app = create_app()
    return TestClient(app)
