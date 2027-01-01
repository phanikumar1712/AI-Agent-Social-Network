import json
import pytest
from scripts.calibrate_routing import calibrate


def test_private_calibration_rejects_leakage_and_hides_queries(tmp_path):
    (tmp_path / "profiles.json").write_text(
        json.dumps({"p": "private post", "q": "secret query"})
    )
    train = tmp_path / "train.jsonl"
    hold = tmp_path / "holdout.jsonl"
    row = dict(query="private post", positive=["p"], hard_negative=["q"], unrelated=[])
    train.write_text(json.dumps(row))
    hold.write_text(json.dumps(dict(row, query="PRIVATE  post ")))
    with pytest.raises(ValueError, match="overlap"):
        calibrate(train, hold, 0.95)
    hold.write_text(
        json.dumps(dict(row, query="secret query", positive=["q"], hard_negative=["p"]))
    )
    result = calibrate(train, hold, 0.95)
    assert result["holdout_meets_precision"]
    assert "private post" not in json.dumps(result)
    assert "secret query" not in json.dumps(result)
    hold.write_text(json.dumps(dict(row, query="secret query")))
    assert not calibrate(train, hold, 0.95)["holdout_meets_precision"]
    hold.write_text(json.dumps(dict(row, hard_negative=["p"])))
    with pytest.raises(ValueError, match="conflicting"):
        calibrate(train, hold, 0.95)
