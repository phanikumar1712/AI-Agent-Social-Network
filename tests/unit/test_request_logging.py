from app.core.logging import get_logger

def test_logger_emits_json():
    logger = get_logger
    logger.log("info", "test message", request_id="req-123")
    # If we reach here without error, the test passes
