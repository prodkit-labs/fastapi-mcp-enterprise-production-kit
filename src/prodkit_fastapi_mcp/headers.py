from __future__ import annotations

ALLOWED_HEADERS = {"x-request-id", "x-tenant-id"}
BLOCKED_HEADER_PREFIXES = ("authorization", "cookie", "x-api-key")


def filter_forward_headers(headers: dict[str, str]) -> tuple[dict[str, str], list[str]]:
    forwarded: dict[str, str] = {}
    blocked: list[str] = []
    for name, value in headers.items():
        normalized = name.lower()
        if normalized in ALLOWED_HEADERS:
            forwarded[normalized] = value
        elif normalized.startswith(BLOCKED_HEADER_PREFIXES):
            blocked.append(normalized)
    return forwarded, sorted(blocked)
