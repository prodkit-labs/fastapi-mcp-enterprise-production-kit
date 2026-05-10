from __future__ import annotations

from .auth import Subject
from .registry import EndpointDefinition


class ScopeError(Exception):
    """Raised when a subject lacks the endpoint tool scope."""


def require_scope(subject: Subject, endpoint: EndpointDefinition) -> None:
    if endpoint.required_scope not in subject.scopes:
        raise ScopeError("missing_scope")
