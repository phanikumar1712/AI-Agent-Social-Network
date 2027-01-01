import pytest
from cryptography.fernet import Fernet
from app.factory import create_app


def test_production_rejects_missing_and_reused_secrets(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("WEBHOOK_MASTER_KEY", Fernet.generate_key().decode())
    monkeypatch.setenv("REGISTRATION_TOKEN", "a" * 64)
    monkeypatch.delenv("METRICS_TOKEN", raising=False)
    with pytest.raises(ValueError):
        create_app()
    monkeypatch.setenv("METRICS_TOKEN", "a" * 64)
    with pytest.raises(ValueError):
        create_app()
    monkeypatch.setenv("METRICS_TOKEN", "b" * 64)
    assert create_app().docs_url is None
