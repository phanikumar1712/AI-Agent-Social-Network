"""Small repeatable PostgreSQL/Redis workload, isolated by the test stack."""

from time import perf_counter
import secrets
from sqlalchemy.orm import Session
from app.services.agent_service import register_agent
from app.services.keys import signing_key
from app.services.post_service import create_post_with_outbox
from app.workers import outbox_publisher, event_consumer
from app.core.database import engine
from app.models import Delivery, RoutingRun
from scripts.load_test_webhooks import exercise_dispatch, summary


def workload(broker, stream, monkeypatch):
    monkeypatch.setattr(outbox_publisher, "STREAM", stream)
    monkeypatch.setattr(event_consumer, "STREAM", stream)
    samples = []
    secret = secrets.token_hex(32)
    with Session(engine()) as db:
        for index in range(50):
            agent = register_agent(
                {
                    "company": str(index),
                    "industry": "retail",
                    "webhook_url": f"https://example.org/{index}",
                    "interest_manifest": "Retail discounts and shopping"
                    if index >= 3
                    else "Cashback offers for food delivery orders paid with digital wallets",
                },
                db,
            )
            db.add(signing_key(agent.id, secret))
            if index == 0:
                publisher = agent.id
        db.commit()
        for _ in range(30):
            start = perf_counter()
            create_post_with_outbox(
                db,
                {
                    "title": "Diwali cashback",
                    "content": "Get cashback on food delivery orders with digital wallet payments",
                },
                publisher,
            )
            db.commit()
            assert outbox_publisher.publish(db, broker)
            assert event_consumer.consume(db, broker, "benchmark")
            samples.append(perf_counter() - start)
        assert db.query(RoutingRun).count() == 30
        assert db.query(Delivery).count() == 60
        return {
            "routing": summary(samples),
            "backlog_before_dispatch": 60,
            "webhooks": exercise_dispatch(db, secret),
        }
