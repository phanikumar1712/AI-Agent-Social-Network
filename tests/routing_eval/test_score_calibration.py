from scripts.evaluate_routing import evaluate_dataset
from app.services import vectors
import numpy as np

DATA = "tests/routing_eval/datasets/seed_cases.jsonl"


def test_metrics_depend_on_predictions(monkeypatch):
    def vector(text):
        if "mechanical" in text:
            return np.array([0.76, (1 - 0.76**2) ** 0.5])
        return np.array([1.0, 0.0])

    monkeypatch.setattr(vectors, "encode", vector)
    report = evaluate_dataset(DATA, 0.75)
    assert report["dataset_version"] == "seed-v2"
    assert report["positive_recall_rate"] == 1
    assert report["precision"] < 1
    assert report["hard_negative_detection_rate"] == 0
    assert "agent-C" in report["results"][0]["near_threshold"]
    assert evaluate_dataset(DATA, 0.9)["hard_negative_detection_rate"] > 0
