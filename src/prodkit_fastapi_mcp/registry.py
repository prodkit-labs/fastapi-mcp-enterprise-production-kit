from __future__ import annotations

from dataclasses import dataclass
from typing import Any


class RegistryError(Exception):
    """Raised when an endpoint is not registered for MCP exposure."""


@dataclass(frozen=True)
class EndpointDefinition:
    endpoint_id: str
    tool_name: str
    method: str
    path: str
    tag: str
    required_scope: str
    deployment_mode: str
    description: str


ENDPOINTS: dict[str, EndpointDefinition] = {
    "read_account_summary": EndpointDefinition(
        endpoint_id="read_account_summary",
        tool_name="read_account_summary",
        method="GET",
        path="/internal/account-summary",
        tag="account",
        required_scope="account:read",
        deployment_mode="same_app",
        description="Read a synthetic account summary.",
    ),
    "search_internal_docs": EndpointDefinition(
        endpoint_id="search_internal_docs",
        tool_name="search_internal_docs",
        method="POST",
        path="/internal/docs/search",
        tag="docs",
        required_scope="docs:search",
        deployment_mode="same_app",
        description="Search synthetic internal docs.",
    ),
    "create_support_note": EndpointDefinition(
        endpoint_id="create_support_note",
        tool_name="create_support_note",
        method="POST",
        path="/internal/support-notes",
        tag="support",
        required_scope="support:write",
        deployment_mode="remote_mcp",
        description="Create a synthetic support note.",
    ),
}


def get_endpoint(endpoint_id: str) -> EndpointDefinition:
    try:
        return ENDPOINTS[endpoint_id]
    except KeyError as exc:
        raise RegistryError("endpoint_not_registered") from exc


def list_tools() -> list[dict[str, Any]]:
    return [
        {
            "endpoint_id": endpoint.endpoint_id,
            "tool_name": endpoint.tool_name,
            "required_scope": endpoint.required_scope,
            "deployment_mode": endpoint.deployment_mode,
            "description": endpoint.description,
        }
        for endpoint in ENDPOINTS.values()
    ]
