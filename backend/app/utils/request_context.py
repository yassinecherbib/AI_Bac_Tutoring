"""Request-scoped correlation ID helpers used by logs and error payloads."""

from contextvars import ContextVar, Token


_request_id: ContextVar[str] = ContextVar("request_id", default="unknown")


def set_request_id(value: str) -> Token:
    return _request_id.set(value)


def reset_request_id(token: Token) -> None:
    _request_id.reset(token)


def get_request_id() -> str:
    return _request_id.get()
