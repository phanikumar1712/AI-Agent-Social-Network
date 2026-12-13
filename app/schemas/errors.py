from .common import ErrorResponse, ErrorDetail


class ValidationError(ErrorResponse):
    code: str = "validation_error"


class NotFoundError(ErrorResponse):
    code: str = "not_found"


class UnauthorizedError(ErrorResponse):
    code: str = "unauthorized"


class ForbiddenError(ErrorResponse):
    code: str = "forbidden"


class ServerError(ErrorResponse):
    code: str = "server_error"
