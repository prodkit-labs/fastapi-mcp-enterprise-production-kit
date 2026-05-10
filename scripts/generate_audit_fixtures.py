from __future__ import annotations

from pathlib import Path

from prodkit_fastapi_mcp.auth import issue_local_token
from prodkit_fastapi_mcp.server import EndpointToolServer
from prodkit_fastapi_mcp.settings import get_settings


def main() -> None:
    settings = get_settings()
    server = EndpointToolServer(settings=settings)
    account_token = issue_local_token(
        "local-developer",
        frozenset({"account:read"}),
        secret=settings.demo_token,
        ttl_seconds=settings.token_ttl_seconds,
    )
    docs_token = issue_local_token(
        "docs-reader",
        frozenset({"docs:search"}),
        secret=settings.demo_token,
        ttl_seconds=settings.token_ttl_seconds,
    )
    server.call_tool(
        "read_account_summary",
        {},
        {"x-request-id": "req_demo", "authorization": "blocked"},
        account_token,
    )
    server.call_tool("read_account_summary", {}, {}, docs_token)
    server.call_tool("unknown", {}, {}, account_token)
    server.call_tool("read_account_summary", {}, {}, None)
    server.audit.write_jsonl(Path("examples/fixtures/audit-events.jsonl"))


if __name__ == "__main__":
    main()
