from app.routing.pipeline import rank
from app.models import Agent


def test_boundary_tie_and_cap():
    rows = [
        (Agent(id=name), distance)
        for name, distance in [
            ("z", 2),
            ("b", 0.25),
            ("a", 0.25),
            ("match", 0),
            ("opt", 0.1),
        ]
    ]
    assert [(a.id, s, d) for a, s, d in rank(rows, 0.75, 2, {"opt": 0.95})] == [
        ("match", 1, "selected"),
        ("opt", 0.9, "below_threshold"),
        ("a", 0.75, "selected"),
        ("b", 0.75, "recipient_cap"),
        ("z", -1, "below_threshold"),
    ]
