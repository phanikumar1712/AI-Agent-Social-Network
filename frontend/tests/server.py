"""Disposable browser test server. Bind to loopback only."""

from tempfile import TemporaryDirectory

import numpy as np
import uvicorn
from fakeredis import FakeRedis
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.api.v1.endpoints import workspace
from app.core import rate_limit
from app.core.database import get_session
from app.dependencies.auth import digest
from app.factory import create_app
from app.models import Agent
from app.models.base import Base
from app.services import vectors
from app.services.operators import issue

if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        engine = create_engine(f"sqlite:///{directory}/browser.db")
        Base.metadata.create_all(engine)
        server = FakeRedis(decode_responses=True)
        workspace.store = lambda: server
        rate_limit.charge = lambda agent: None
        vectors.encode = lambda text: np.ones(384)
        vectors.MODEL = "test"
        app = create_app()

        def database():
            with Session(engine) as db:
                yield db

        app.dependency_overrides[get_session] = database
        with Session(engine) as db:
            for name in ("mobile", "desktop", "mobile-held", "desktop-held"):
                company = Agent(
                    company=name, industry="Transport", interest_manifest="Rail"
                )
                other = Agent(
                    company="Other", industry="Food", interest_manifest="Bakery"
                )
                db.add_all([company, other])
                db.commit()
                code = issue(
                    server,
                    name,
                    {company.id: ["publish", "edit", "reply"], other.id: []},
                )
                server.rename(
                    "relay:invite:" + digest(code), "relay:invite:" + digest(name)
                )
        uvicorn.run(app, host="127.0.0.1", port=4173)
