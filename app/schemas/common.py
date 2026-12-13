from pydantic import BaseModel


def normalize_error(code: str, message: str, details: list | None = None, request_id: str | None = None) -> dict:
    """Return a standardized error response dict."""
    return {
        "code": code,
        "message": message,
        "details": details or [],
        "request_id": request_id,
    }


class TimestampModel(BaseModel):
    created_at: str | None = None
    updated_at: str | None = None


class ErrorDetail(BaseModel):
    field: str | None = None
    message: str | None = None

    def __getitem__(self, key: str):
        return getattr(self, key)


class APIError(BaseModel):
    code: str
    message: str
    details: list[ErrorDetail] | None = None
    request_id: str | None = None


class ErrorResponse(BaseModel):
    error: APIError