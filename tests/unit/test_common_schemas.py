from app.schemas.common import normalize_error, ErrorDetail


def test_normalize_error_creates_dict():
    err = normalize_error("test_code", "test message", [ErrorDetail(field="f", message="m")], "req-123")
    assert err["code"] == "test_code"
    assert err["message"] == "test message"
    assert err["details"][0]["field"] == "f"
    assert err["request_id"] == "req-123"
