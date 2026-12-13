from fastapi import HTTPException, status


class APIError(HTTPException):
    def __init__(self, code: str, message: str, details: list | None = None, request_id: str | None = None):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": code, "message": message, "details": details, "request_id": request_id},
        )
