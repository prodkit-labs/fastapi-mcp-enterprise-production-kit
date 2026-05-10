from fastapi.testclient import TestClient

from prodkit_fastapi_mcp.app import create_app


def test_fastapi_tool_path() -> None:
    client = TestClient(create_app())

    assert client.get("/healthz").json() == {"status": "ok"}
    assert len(client.get("/tools").json()) == 3
    token = client.post(
        "/demo/token",
        json={"subject_id": "developer", "scopes": ["account:read"]},
    ).json()["access_token"]

    response = client.post(
        "/tools/read_account_summary",
        headers={"authorization": f"Bearer {token}"},
        json={"payload": {}, "headers": {"x-request-id": "req_1", "authorization": "blocked"}},
    )

    assert response.status_code == 200
    assert response.json()["result"]["account_id"] == "acct_demo"
