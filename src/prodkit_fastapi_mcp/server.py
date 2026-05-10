from __future__ import annotations

from typing import Any

from .audit import AuditRecorder
from .auth import AuthError, authenticate_local_token
from .headers import filter_forward_headers
from .registry import RegistryError, get_endpoint, list_tools
from .scopes import ScopeError, require_scope
from .settings import Settings, get_settings


class EndpointToolServer:
    def __init__(
        self,
        *,
        settings: Settings | None = None,
        audit: AuditRecorder | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.audit = audit or AuditRecorder()

    def list_tools(self) -> list[dict[str, Any]]:
        return list_tools()

    def call_tool(
        self,
        endpoint_id: str,
        payload: dict[str, Any],
        headers: dict[str, str],
        token: str | None,
    ) -> dict[str, Any]:
        try:
            endpoint = get_endpoint(endpoint_id)
        except RegistryError as exc:
            self.audit.record(
                subject_id=None,
                endpoint_id=endpoint_id,
                tool_name=endpoint_id,
                scope_result="not_checked",
                header_result="not_checked",
                deployment_mode="unknown",
                outcome="denied",
                reason=str(exc),
            )
            return {"ok": False, "error": str(exc)}

        try:
            subject = authenticate_local_token(token, secret=self.settings.demo_token)
        except AuthError as exc:
            self.audit.record(
                subject_id=None,
                endpoint_id=endpoint.endpoint_id,
                tool_name=endpoint.tool_name,
                scope_result="not_checked",
                header_result="not_checked",
                deployment_mode=endpoint.deployment_mode,
                outcome="denied",
                reason=str(exc),
            )
            return {"ok": False, "error": str(exc)}

        try:
            require_scope(subject, endpoint)
        except ScopeError as exc:
            self.audit.record(
                subject_id=subject.subject_id,
                endpoint_id=endpoint.endpoint_id,
                tool_name=endpoint.tool_name,
                scope_result="denied",
                header_result="not_checked",
                deployment_mode=endpoint.deployment_mode,
                outcome="denied",
                reason=str(exc),
            )
            return {"ok": False, "error": str(exc)}

        forwarded_headers, blocked_headers = filter_forward_headers(headers)
        result = self._execute(endpoint_id, payload)
        self.audit.record(
            subject_id=subject.subject_id,
            endpoint_id=endpoint.endpoint_id,
            tool_name=endpoint.tool_name,
            scope_result="allowed",
            header_result="filtered" if blocked_headers else "allowed",
            deployment_mode=endpoint.deployment_mode,
            outcome="allowed",
            reason="ok",
            metadata={
                "forwarded_headers": ",".join(sorted(forwarded_headers)),
                "blocked_headers": ",".join(blocked_headers),
            },
        )
        return {
            "ok": True,
            "result": result,
            "forwarded_headers": forwarded_headers,
            "blocked_headers": blocked_headers,
            "deployment_mode": endpoint.deployment_mode,
        }

    def _execute(self, endpoint_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        if endpoint_id == "read_account_summary":
            return {"account_id": "acct_demo", "plan": "team", "seats": 12}
        if endpoint_id == "search_internal_docs":
            query = str(payload.get("query", "")).lower()
            docs = [
                {"id": "auth-boundary", "title": "Auth boundary"},
                {"id": "remote-deployment", "title": "Remote deployment"},
            ]
            return {"matches": [doc for doc in docs if query in doc["title"].lower()]}
        if endpoint_id == "create_support_note":
            return {"note_id": "note_demo", "status": "created"}
        raise RegistryError("endpoint_not_registered")
