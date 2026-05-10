from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from dataclasses import dataclass


class AuthError(Exception):
    """Raised when a local token is missing, invalid, or expired."""


@dataclass(frozen=True)
class Subject:
    subject_id: str
    scopes: frozenset[str]


def _b64_encode(payload: bytes) -> str:
    return base64.urlsafe_b64encode(payload).decode("ascii").rstrip("=")


def _b64_decode(payload: str) -> bytes:
    return base64.urlsafe_b64decode(payload + ("=" * (-len(payload) % 4)))


def issue_local_token(
    subject_id: str,
    scopes: frozenset[str],
    *,
    secret: str,
    ttl_seconds: int,
) -> str:
    now = int(time.time())
    body = {"sub": subject_id, "scopes": sorted(scopes), "iat": now, "exp": now + ttl_seconds}
    encoded = _b64_encode(json.dumps(body, separators=(",", ":")).encode("utf-8"))
    signature = hmac.new(secret.encode("utf-8"), encoded.encode("ascii"), hashlib.sha256)
    return f"{encoded}.{_b64_encode(signature.digest())}"


def authenticate_local_token(token: str | None, *, secret: str) -> Subject:
    if not token:
        raise AuthError("missing_token")
    try:
        encoded, signature = token.split(".", 1)
    except ValueError as exc:
        raise AuthError("malformed_token") from exc
    expected = hmac.new(secret.encode("utf-8"), encoded.encode("ascii"), hashlib.sha256)
    if not hmac.compare_digest(_b64_encode(expected.digest()), signature):
        raise AuthError("invalid_signature")
    body = json.loads(_b64_decode(encoded))
    if int(body["exp"]) < int(time.time()):
        raise AuthError("expired_token")
    return Subject(str(body["sub"]), frozenset(str(scope) for scope in body["scopes"]))
