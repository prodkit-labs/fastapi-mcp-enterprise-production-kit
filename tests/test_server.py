from prodkit_fastapi_mcp.audit import AuditRecorder
from prodkit_fastapi_mcp.auth import issue_local_token
from prodkit_fastapi_mcp.server import EndpointToolServer
from prodkit_fastapi_mcp.settings import Settings


def token(scopes: frozenset[str]) -> str:
    return issue_local_token(
        "developer",
        scopes,
        secret="test-secret",
        ttl_seconds=60,
    )


def server() -> EndpointToolServer:
    return EndpointToolServer(
        settings=Settings(demo_token="test-secret", token_ttl_seconds=60),
        audit=AuditRecorder(),
    )


def test_call_registered_endpoint_tool() -> None:
    local_server = server()

    result = local_server.call_tool(
        "read_account_summary",
        {},
        {"x-request-id": "req_1", "authorization": "blocked"},
        token(frozenset({"account:read"})),
    )

    assert result["ok"] is True
    assert result["result"]["account_id"] == "acct_demo"
    assert result["forwarded_headers"] == {"x-request-id": "req_1"}
    assert result["blocked_headers"] == ["authorization"]
    assert local_server.audit.events[-1].header_result == "filtered"


def test_missing_scope_is_denied() -> None:
    result = server().call_tool(
        "read_account_summary",
        {},
        {},
        token(frozenset({"docs:search"})),
    )

    assert result == {"ok": False, "error": "missing_scope"}


def test_unknown_endpoint_records_audit() -> None:
    local_server = server()

    result = local_server.call_tool("unknown", {}, {}, token(frozenset({"account:read"})))

    assert result == {"ok": False, "error": "endpoint_not_registered"}
    assert local_server.audit.events[-1].deployment_mode == "unknown"
