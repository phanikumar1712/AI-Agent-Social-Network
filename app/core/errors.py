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
    def __init__(self, code: str, message: str, status_code: int = status.HTTP_400_BAD_REQUEST, 
                 details: list | None = None, request_id: str | None = None):
        self.code = code
        self.message = message
        self.details = details or []
        self.request_id = request_id
        super().__init__(
            status_code=status_code,
            detail={"code": code, "message": message, "details": self.details, "request_id": self.request_id},
        )


class ValidationError(APIError):
    def __init__(self, message: str = "Validation error", details: list | None = None, 
                 request_id: str | None = None):
        super().__init__(code="validation_error", message=message, details=details, request_id=request_id)


class NotFoundError(APIError):
    def __init__(self, message: str = "Not found", details: list | None = None, 
                 request_id: str | None = None):
        super().__init__(code="not_found", message=message, details=details, request_id=request_id)


class ConflictError(APIError):
    def __init__(self, message: str = "Conflict", details: list | None = None, 
                 request_id: str | None = None):
        super().__init__(code="conflict", message=message, details=details, request_id=request_id)


class RateLimitError(APIError):
    def __init__(self, message: str = "Rate limit exceeded", details: list | None = None, 
                 request_id: str | None = None, retry_after: int | None = None):
        super().__init__(code="rate_limit", message=message, details=details, request_id=request_id)
        self.retry_after = retry_after


class InternalError(APIError):
    def __init__(self, message: str = "Internal error", details: list | None = None, 
                 request_id: str | None = None):
        super().__init__(code="internal_error", message=message, details=details, request_id=request_id)