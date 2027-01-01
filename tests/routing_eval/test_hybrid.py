import pytest
from app.models import Agent
from app.routing.pipeline import decide
from app.core.config import Settings
from scripts.evaluate_routing import evaluate_dataset


def test_rerank_before_cap_and_preserve_agent_floor():
    pairs = [
        (Agent(id="semantic", interest_manifest="programmer"), 0.24),
        (Agent(id="exact", interest_manifest="Software engineer"), 0.30),
        (Agent(id="strict", interest_manifest="software engineer"), 0.29),
    ]
    rows = list(
        decide(pairs, 0.75, 1, {"strict": 0.75}, "software engineer", "hybrid-v1")
    )
    assert [(r.agent.id, r.state) for r in rows] == [
        ("strict", "below_threshold"),
        ("exact", "selected"),
        ("semantic", "recipient_cap"),
    ]
    assert rows[1].score == pytest.approx(0.79)
    assert rows[1].cosine == pytest.approx(0.7)


@pytest.mark.parametrize(
    "query,distance",
    [("software software", 0.3), ("software engineer", 0.5), ("", 0.3)],
)
def test_weak_or_repeated_terms_do_not_boost(query, distance):
    agent = Agent(id="a", interest_manifest="software engineer")
    (row,) = decide([(agent, distance)], 0.75, 1, {}, query, "hybrid-v1")
    assert row.score == row.cosine
    assert row.state == "below_threshold"


@pytest.mark.parametrize(
    "key,value",
    [
        ("TOP_K", "0"),
        ("MAX_RECIPIENTS", "-1"),
        ("SCORE_THRESHOLD", "nan"),
        ("RERANKER_PROVIDER", "typo"),
    ],
)
def test_invalid_settings_fail_at_startup(monkeypatch, key, value):
    monkeypatch.setenv(key, value)
    with pytest.raises(ValueError):
        Settings()


def test_unselected_precision_is_undefined(monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "top_k", 1)
    report = evaluate_dataset(
        "tests/routing_eval/datasets/business/cases.jsonl", 1, "hybrid-v1"
    )
    assert report["precision"] is None
    assert report["positives"] == 12
    assert report["total_cases"] == 14
    assert all(len(row["scores"]) == 1 for row in report["results"])
