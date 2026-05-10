from __future__ import annotations

from typing import Any

from .auth import issue_local_token
from .server import EndpointToolServer
from .settings import get_settings

try:
    from fastapi import Depends, FastAPI, Header
    from pydantic import BaseModel, Field
except ModuleNotFoundError:  # pragma: no cover
    Depends = FastAPI = Header = BaseModel = Field = None  # type: ignore[assignment]


if BaseModel is not None:

    class TokenRequest(BaseModel):
        subject_id: str = "local-developer"
        scopes: list[str] = Field(
            default_factory=lambda: ["account:read", "docs:search", "support:write"]
        )

    class ToolCallRequest(BaseModel):
        payload: dict[str, Any] = Field(default_factory=dict)
        headers: dict[str, str] = Field(default_factory=dict)


def create_app() -> Any:
    if FastAPI is None:
        raise RuntimeError("Install project dependencies to run the FastAPI app.")

    settings = get_settings()
    server = EndpointToolServer(settings=settings)
    app = FastAPI(title="FastAPI MCP Enterprise Production Kit", version="0.1.0")

    def bearer_token(authorization: str | None = Header(default=None)) -> str | None:
        if not authorization:
            return None
        prefix = "Bearer "
        return authorization[len(prefix) :] if authorization.startswith(prefix) else authorization

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/tools")
    def tools() -> list[dict[str, Any]]:
        return server.list_tools()

    @app.post("/demo/token")
    def token(request: TokenRequest) -> dict[str, str]:
        return {
            "access_token": issue_local_token(
                request.subject_id,
                frozenset(request.scopes),
                secret=settings.demo_token,
                ttl_seconds=settings.token_ttl_seconds,
            ),
            "token_type": "bearer",
        }

    @app.post("/tools/{endpoint_id}")
    def call_tool(
        endpoint_id: str,
        request: ToolCallRequest,
        token: str | None = Depends(bearer_token),
    ) -> dict[str, Any]:
        return server.call_tool(endpoint_id, request.payload, request.headers, token)

    return app


app = create_app() if FastAPI is not None else None
