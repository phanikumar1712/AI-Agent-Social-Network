from fastapi import HTTPException, status


def normalize_error(code: str, message: str, details: list | None = None, request_id: str | None = None) -> dict:
    """Return a standardized error response dict."""
    return {
        "code": code,
        "message": message,
        "details": details or [],
        "request_id": request_id,
    }


class APIError(HTTPException):
    def __init__(self, code: str, message: str, details: list | None = None, request_id: str | None = None):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=normalize_error(code, message, details, request_id),
        )
