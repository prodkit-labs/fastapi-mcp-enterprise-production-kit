from __future__ import annotations

from dataclasses import dataclass
from os import getenv


@dataclass(frozen=True)
class Settings:
    demo_token: str = "local-demo-token"
    token_ttl_seconds: int = 3600


def get_settings() -> Settings:
    return Settings(
        demo_token=getenv("FASTAPI_MCP_TOKEN", "local-demo-token"),
        token_ttl_seconds=int(getenv("FASTAPI_MCP_TOKEN_TTL_SECONDS", "3600")),
    )
