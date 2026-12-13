from pydantic import BaseModel
from typing import Any


class Timestamp(BaseModel):
    created_at: str | None = None
    updated_at: str | None = None


class UUID(BaseModel):
    id: str


class ErrorDetail(BaseModel):
    field: str
    message: str


class ErrorResponse(BaseModel):
    error: dict[str, Any]


class Pagination(BaseModel):
    page: int = 1
    per_page: int = 20
    total: int | None = None


class ResponseEnvelope(BaseModel):
    data: Any | None = None
    meta: dict[str, Any] | None = None


def normalize_error(code: str, message: str, details: list[ErrorDetail] | None = None, request_id: str | None = None) -> dict:
    payload: dict = {"code": code, "message": message}
    if details:
        payload["details"] = [d.model_dump() for d in details]
    if request_id:
        payload["request_id"] = request_id
    return payload
