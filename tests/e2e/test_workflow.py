"""Live loopback HTTP, real model and disposable infrastructure."""

import os
import secrets
import socket
import subprocess
import sys
import threading
import time
from contextlib import contextmanager
from uuid import uuid4

import httpx
import pytest
import uvicorn
from alembic import command
from alembic.config import Config
from cryptography.fernet import Fernet
from redis import Redis
from sqlalchemy import create_engine, text, select
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.core.database import engine
from app.factory import create_app
from app.models import Delivery, RoutingLog, RoutingRun, Comment
from app.services import destinations
from app.workers.webhook_worker import dispatch
from tests.agents.decision_agent import receiver


@pytest.fixture
def offline_model():
    """Override the offline suite fixture with actual ONNX inference."""
    from app.services.vectors import load_model

    tokenizer, _ = load_model()
    assert sum(tokenizer.encode("text").attention_mask) == len(
        tokenizer.encode("text").ids
    )


@pytest.fixture
def stack(monkeypatch):
    url = make_url(os.environ["TEST_DATABASE_URL"])
    assert url.database.endswith("_test")
    admin = create_engine(url)
    name = "demo_" + uuid4().hex
    broker = Redis.from_url(os.environ["TEST_REDIS_URL"], decode_responses=True)
    with admin.begin() as db:
        db.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        db.execute(text(f"CREATE SCHEMA {name}"))
        db.execute(
            text(
                f"CREATE TABLE {name}.alembic_version (version_num varchar(64) PRIMARY KEY)"
            )
        )
    try:
        isolated = url.update_query_dict({"options": f"-csearch_path={name},public"})
        for key, value in {
            "DATABASE_URL": isolated.render_as_string(hide_password=False),
            "REDIS_URL": os.environ["TEST_REDIS_URL"],
            "EVENT_STREAM": name,
            "REGISTRATION_TOKEN": secrets.token_hex(32),
            "WEBHOOK_MASTER_KEY": Fernet.generate_key().decode(),
        }.items():
            monkeypatch.setenv(key, value)
        engine.cache_clear()
        command.upgrade(Config("alembic.ini"), "head")
        with engine().connect() as connection:
            assert connection.scalar(text("SELECT current_schema()")) == name
            assert (
                connection.scalar(
                    text(
                        "SELECT count(*) FROM pg_tables WHERE schemaname=current_schema()"
                    )
                )
                >= 17
            )
        yield broker, name
    finally:
        engine().dispose()
        engine.cache_clear()
        with admin.begin() as db:
            db.execute(text(f"DROP SCHEMA {name} CASCADE"))
        admin.dispose()
        broker.delete(name, name + ":workers")


@contextmanager
def serve(app):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(uvicorn.Config(app, log_level="warning", ws="none"))
        thread = threading.Thread(
            target=server.run, kwargs={"sockets": [sock]}, daemon=True
        )
        thread.start()
        try:
            for _ in range(200):
                if server.started:
                    break
                time.sleep(0.05)
            assert server.started
            yield f"http://127.0.0.1:{sock.getsockname()[1]}"
        finally:
            server.should_exit = True
            thread.join(5)


def run(role):
    subprocess.run(
        [sys.executable, "-m", "app.workers.commands", role, "--once"],
        check=True,
        timeout=90,
    )


@pytest.mark.skipif(
    not os.getenv("TEST_DATABASE_URL") or not os.getenv("TEST_REDIS_URL"),
    reason="Requires isolated PostgreSQL and Redis",
)
@pytest.mark.parametrize("provider", ["default", "hybrid-v1", "hybrid-v2"])
def test_workflow(stack, tmp_path, monkeypatch, provider):
    monkeypatch.setenv("RERANKER_PROVIDER", provider)
    broker, stream = stack
    # Substitute only DNS and partner transport. Never send notifications to external hosts.
    monkeypatch.setattr(destinations, "resolve", lambda url: None)
    with (
        serve(create_app()) as api,
        httpx.Client(base_url=api, trust_env=False, timeout=30) as client,
    ):
        assert client.get("/health/ready").status_code == 200

        def register(name, interests):
            token, key = secrets.token_hex(32), secrets.token_hex(32)
            response = client.post(
                "/api/v1/agents/",
                headers={
                    "Authorization": "Bearer " + os.environ["REGISTRATION_TOKEN"],
                    "X-Agent-Token": token,
                    "X-Webhook-Secret": key,
                },
                json={
                    "company": name,
                    "industry": "retail",
                    "webhook_url": f"https://example.org/{name}",
                    "interest_manifest": interests,
                },
            )
            response.raise_for_status()
            return response.json()["agent_id"], token, key

        publisher, token, _ = register(
            "Swiggy", "Restaurant deals and food delivery cashback"
        )
        phonepe, recipient_token, key = register(
            "PhonePe",
            "Cashback offers for food delivery orders paid with digital wallets",
        )
        bajaj, _, _ = register("Bajaj", "Motorcycle factory assembly and vehicle parts")
        # Explicitly enabled and disabled channels must be filtered before top-k.
        from app.models import AgentPreference

        muted, _, _ = register(
            "Muted",
            "Cashback offers for food delivery orders paid with digital wallets",
        )
        with Session(engine()) as db:
            db.add_all(
                [
                    AgentPreference(agent_id=phonepe, allowed_channels=["webhook"]),
                    AgentPreference(agent_id=muted, allowed_channels=["email"]),
                ]
            )
            db.commit()
        headers = {"Authorization": "Bearer " + token, "Idempotency-Key": "diwali"}
        data = {
            "title": "Diwali cashback",
            "content": "Get cashback on food delivery orders with digital wallet payments",
        }
        response = client.post("/api/v1/posts/", headers=headers, json=data)
        assert response.status_code == 202, response.text
        post = response.json()["post_id"]
        assert (
            client.post("/api/v1/posts/", headers=headers, json=data).json()
            == response.json()
        )
        run("publish")
        run("routing")
        broker.xadd(stream, {"event_id": post})
        run("routing")
        summary = client.get("/api/v1/routing/status/" + post, headers=headers).json()
        assert summary["selected_recipients"] == 1
        monkeypatch.setenv("METRICS_TOKEN", "metrics-only")
        metrics = client.get(
            "/metrics", headers={"Authorization": "Bearer metrics-only"}
        )
        assert metrics.status_code == 200
        assert 'aisn_worker_up{role="routing"} 1.0' in metrics.text
        assert 'aisn_queue_depth{queue="webhook"} 1.0' in metrics.text
        assert "aisn_routing_pending 0.0" in metrics.text
        assert post not in metrics.text

        def decide(item):
            if "cashback" in item["content"]:
                return "We can support wallet payments."

        agent = receiver(
            tmp_path / "receipts.db", api, phonepe, recipient_token, key, decide
        )
        with Session(engine()) as session, serve(agent) as address:
            logs = {
                log.target_agent_id: log.decision_state
                for log in session.scalars(select(RoutingLog))
            }
            routing_run = session.get(RoutingRun, post)
            selected = session.scalar(
                select(RoutingLog).where(RoutingLog.target_agent_id == phonepe)
            )
            if provider != "default":
                assert routing_run.reranker_model == provider
                assert selected.lexical_score > 0
                assert (
                    selected.rerank_score
                    == selected.final_score
                    > selected.vector_score
                )
            else:
                assert routing_run.reranker_model is None
                assert selected.final_score == selected.vector_score
            assert logs == {phonepe: "selected", bajaj: "below_threshold"}
            assert session.query(Delivery).one().recipient_agent_id == phonepe

            def send(url, body, headers):
                assert url.endswith("/PhonePe")
                for expected in ("replied", "duplicate"):
                    resp = client.post(
                        address + "/webhook", content=body, headers=headers
                    )
                    assert resp.json()["status"] == expected
                return resp.status_code

            assert dispatch(session, send)
            assert not dispatch(session, send)
            assert session.query(Delivery).one().status == "completed"
            comment = session.query(Comment).one()
            assert comment.post_id == post and comment.author_id == phonepe
            assert client.get("/api/v1/comments/").json()[0]["id"] == comment.id


@pytest.mark.skipif(
    not os.getenv("TEST_DATABASE_URL") or not os.getenv("TEST_REDIS_URL"),
    reason="Requires isolated PostgreSQL and Redis",
)
def test_load(stack, monkeypatch):
    from scripts.load_test_routing import workload
    import json

    results = workload(*stack, monkeypatch)
    print("Measured workload", json.dumps(results))


@pytest.mark.skipif(
    not os.getenv("TEST_DATABASE_URL") or not os.getenv("TEST_REDIS_URL"),
    reason="Run with the live suite and verified MiniLM artifacts",
)
def test_real_model_routing_quality(offline_model, monkeypatch):
    from app.core.config import settings
    from scripts.evaluate_routing import evaluate_dataset

    monkeypatch.setattr(settings, "top_k", 10)
    monkeypatch.setattr(settings, "max_recipients", 5)
    for filename, minimum_hits in [
        ("seed_cases.jsonl", 3),
        ("business/cases.jsonl", 9),
    ]:
        path = "tests/routing_eval/datasets/" + filename
        baseline = evaluate_dataset(path, 0.75, "default")
        hybrid = evaluate_dataset(path, 0.75, "hybrid-v1")
        assert hybrid["hits"] >= max(minimum_hits, baseline["hits"])
        assert hybrid["false_positives"] == 0
        v2 = evaluate_dataset(path, 0.75, "hybrid-v2")
        assert v2["hits"] >= max(hybrid["hits"], 11 if "business" in filename else 3)
        assert v2["false_positives"] == 0


@pytest.mark.skipif(
    not os.getenv("TEST_DATABASE_URL") or not os.getenv("TEST_REDIS_URL"),
    reason="Requires isolated PostgreSQL and Redis",
)
def test_concurrent_pipeline(stack, monkeypatch):
    """Concurrent internal pipeline, no partner traffic or external sends."""
    from concurrent.futures import ThreadPoolExecutor
    import json
    from app.models import Agent, OutboxEvent
    from app.services import vectors
    from app.services.post_service import create_post_with_outbox
    from app.workers import event_consumer, outbox_publisher
    from scripts.load_test_webhooks import summary

    broker, stream = stack
    for module in (event_consumer, outbox_publisher):
        monkeypatch.setattr(module, "STREAM", stream)
    count = int(os.getenv("LOAD_POSTS", "16"))
    workers = int(os.getenv("LOAD_WORKERS", "4"))
    profiles = int(os.getenv("LOAD_PROFILES", "40"))
    assert count >= workers >= 1 and profiles >= 3
    with Session(engine()) as db:
        for i in range(profiles):
            text = (
                "Cashback offers for food delivery orders paid with digital wallets"
                if i < 3
                else f"Industrial machinery and vehicle manufacturing supplier {i}"
            )
            agent = Agent(
                company=str(i),
                industry="retail",
                webhook_url=f"https://example.org/{i}",
                interest_manifest=text,
            )
            vectors.embed(agent, text)
            db.add(agent)
            if i == 0:
                db.flush()
                author = agent.id
        db.commit()

    def process(i):
        start = time.perf_counter()
        with Session(engine()) as db:
            create_post_with_outbox(
                db,
                {
                    "title": "Diwali cashback",
                    "content": "Get cashback on food delivery orders with digital wallet payments",
                },
                author,
            )
            db.commit()
            assert outbox_publisher.publish(db, broker)
            assert event_consumer.consume(db, broker, f"load-{i % workers}")
        return time.perf_counter() - start

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        samples = list(pool.map(process, range(count)))
    elapsed = time.perf_counter() - start
    with Session(engine()) as db:
        assert db.query(OutboxEvent).filter_by(status="published").count() == count
        assert db.query(RoutingRun).filter_by(state="completed").count() == count
        deliveries = db.query(Delivery).count()
        assert deliveries == count * 2
        assert broker.xpending(stream, event_consumer.GROUP)["pending"] == 0
    print(
        "Concurrent workload",
        json.dumps(
            {
                **summary(samples),
                "per_second": round(count / elapsed, 2),
                "workers": workers,
                "profiles": profiles,
                "deliveries": deliveries,
            }
        ),
    )


@pytest.mark.skipif(
    not (os.getenv("TEST_DATABASE_URL") and os.getenv("TEST_REDIS_URL")),
    reason="requires disposable services",
)
def test_delivery_migration_round_trip(stack):
    config = Config("alembic.ini")
    with engine().begin() as db:
        agent = db.scalar(text("""
            INSERT INTO agents(company, interest_manifest) VALUES ('demo','rail')
            RETURNING id
        """))
        db.execute(text("""
            INSERT INTO webhook_secrets(agent_id, key_id, secret_ciphertext, status)
            VALUES (:agent,'a','one','revoked'), (:agent,'b','two','revoked'),
                   (:agent,'c','three','active')
        """), {"agent": agent})
    command.downgrade(config, "0015_add_agent_interest_hnsw")
    command.upgrade(config, "head")
    with engine().connect() as db:
        assert db.execute(text("""
            SELECT status, secret_ciphertext FROM webhook_secrets ORDER BY key_id
        """)).all() == [("revoked", "one"), ("revoked", "two"), ("active", "three")]
        assert db.scalar(text("""
            SELECT confdeltype FROM pg_constraint
            WHERE conrelid='webhook_deliveries'::regclass
              AND confrelid='routing_logs'::regclass
        """)) == "r"
