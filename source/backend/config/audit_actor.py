"""Bind an authenticated HTTP actor to synchronous ORM audit events."""

from contextvars import ContextVar
from typing import Any

_request: ContextVar[Any] = ContextVar("ticketdesk_audit_request", default=None)


class AuditActorMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        token = _request.set(request)
        try:
            return self.get_response(request)
        finally:
            _request.reset(token)


def current_actor():
    request = _request.get()
    user = getattr(request, "user", None)
    return user if user and user.is_authenticated and user.is_active else None
