from __future__ import annotations

import json

from prodkit_fastapi_mcp.auth import issue_local_token
from prodkit_fastapi_mcp.server import EndpointToolServer
from prodkit_fastapi_mcp.settings import get_settings


def main() -> None:
    settings = get_settings()
    token = issue_local_token(
        "local-developer",
        frozenset({"account:read", "docs:search", "support:write"}),
        secret=settings.demo_token,
        ttl_seconds=settings.token_ttl_seconds,
    )
    server = EndpointToolServer(settings=settings)
    calls = [
        ("read_account_summary", {}, {"x-request-id": "req_demo", "authorization": "blocked"}),
        ("search_internal_docs", {"query": "deployment"}, {"x-tenant-id": "tenant_demo"}),
        ("create_support_note", {"body": "Synthetic note"}, {"cookie": "blocked"}),
    ]
    for endpoint_id, payload, headers in calls:
        result = server.call_tool(endpoint_id, payload, headers, token)
        print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
