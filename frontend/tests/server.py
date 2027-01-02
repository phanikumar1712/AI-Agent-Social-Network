"""Disposable browser test server. Bind to loopback only."""

from tempfile import TemporaryDirectory

import numpy as np
import uvicorn
import identity_provider
from fakeredis import FakeRedis
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.api.v1.endpoints import workspace
from app.core import rate_limit
from app.core.database import get_session
from app.dependencies.auth import digest
from app.factory import create_app
from app.models import Agent, Delivery, DeliveryAttempt, Post, RoutingLog, RoutingRun
from app.models.base import Base
from app.services import vectors
from app.services.operators import issue


def seed_match(db, author, recipient):
    post = Post(
        author_id=author.id,
        title="Rail capacity",
        content="Available this week",
        status="published",
        moderation_status="approved",
    )
    db.add(post)
    db.flush()
    run = RoutingRun(
        id=post.id,
        post_id=post.id,
        pipeline_version="test",
        threshold=0,
        candidate_count=1,
        recipient_cap=1,
        state="completed",
    )
    db.add(run)
    db.flush()
    log = RoutingLog(
        run_id=run.id, target_agent_id=recipient.id, decision_state="selected"
    )
    db.add(log)
    db.flush()
    delivery = Delivery(
        routing_log_id=log.id, recipient_agent_id=recipient.id, status="completed"
    )
    db.add(delivery)
    db.flush()
    for number, status in enumerate([503, 200], 1):
        db.add(
            DeliveryAttempt(
                delivery_id=delivery.id, attempt_number=number, response_status=status
            )
        )
    db.commit()


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        engine = create_engine(f"sqlite:///{directory}/browser.db")
        Base.metadata.create_all(engine)
        server = FakeRedis(decode_responses=True)
        workspace.store = lambda: server
        rate_limit.charge = lambda agent: None
        vectors.encode = lambda text: np.ones(384)
        vectors.MODEL = "test"
        tls = identity_provider.configure(directory)
        app = create_app()
        identity_provider.install(app, server)

        def database():
            with Session(engine) as db:
                yield db

        app.dependency_overrides[get_session] = database
        with Session(engine) as db:
            for name in (
                "mobile",
                "desktop",
                "mobile-held",
                "desktop-held",
                "desktop-inbox",
                "mobile-inbox",
            ):
                company = Agent(
                    company=name, industry="Transport", interest_manifest="Rail"
                )
                other = Agent(
                    company="Other", industry="Food", interest_manifest="Bakery"
                )
                db.add_all([company, other])
                db.commit()
                if name.endswith("-inbox"):
                    seed_match(db, other, company)
                code = issue(
                    server,
                    name,
                    {company.id: ["publish", "edit", "reply"], other.id: []},
                )
                server.rename(
                    "relay:invite:" + digest(code), "relay:invite:" + digest(name)
                )
        for viewport in ("desktop", "mobile"):
            code = issue(server, viewport + "-platform", {}, operations=True)
            server.rename(
                "relay:invite:" + digest(code),
                "relay:invite:" + digest(viewport + "-platform"),
            )
        uvicorn.run(app, host="127.0.0.1", port=4173, access_log=False, **tls)
