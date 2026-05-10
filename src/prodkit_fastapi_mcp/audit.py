from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4


@dataclass(frozen=True)
class AuditEvent:
    timestamp: str
    request_id: str
    subject_id: str | None
    endpoint_id: str
    tool_name: str
    scope_result: str
    header_result: str
    deployment_mode: str
    outcome: str
    reason: str
    metadata: dict[str, str] = field(default_factory=dict)


class AuditRecorder:
    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def record(
        self,
        *,
        subject_id: str | None,
        endpoint_id: str,
        tool_name: str,
        scope_result: str,
        header_result: str,
        deployment_mode: str,
        outcome: str,
        reason: str,
        metadata: dict[str, str] | None = None,
    ) -> AuditEvent:
        event = AuditEvent(
            timestamp=datetime.now(UTC).isoformat(),
            request_id=str(uuid4()),
            subject_id=subject_id,
            endpoint_id=endpoint_id,
            tool_name=tool_name,
            scope_result=scope_result,
            header_result=header_result,
            deployment_mode=deployment_mode,
            outcome=outcome,
            reason=reason,
            metadata=metadata or {},
        )
        self.events.append(event)
        return event

    def write_jsonl(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "".join(json.dumps(asdict(event), sort_keys=True) + "\n" for event in self.events),
            encoding="utf-8",
        )
