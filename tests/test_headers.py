from prodkit_fastapi_mcp.headers import filter_forward_headers


def test_header_allow_list_blocks_sensitive_headers() -> None:
    forwarded, blocked = filter_forward_headers(
        {
            "Authorization": "secret",
            "Cookie": "session",
            "X-Request-Id": "req_1",
            "X-Tenant-Id": "tenant_1",
        }
    )

    assert forwarded == {"x-request-id": "req_1", "x-tenant-id": "tenant_1"}
    assert blocked == ["authorization", "cookie"]
