"""Request context for durable audit records and worker logs."""

from contextvars import ContextVar

request_id = ContextVar("request_id", default=None)
