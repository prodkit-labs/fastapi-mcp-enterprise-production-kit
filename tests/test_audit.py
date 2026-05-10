import json

from prodkit_fastapi_mcp.audit import AuditRecorder


def test_audit_jsonl_contains_required_fields(tmp_path) -> None:
    recorder = AuditRecorder()
    recorder.record(
        subject_id="developer",
        endpoint_id="read_account_summary",
        tool_name="read_account_summary",
        scope_result="allowed",
        header_result="filtered",
        deployment_mode="same_app",
        outcome="allowed",
        reason="ok",
    )
    output = tmp_path / "audit.jsonl"
    recorder.write_jsonl(output)

    event = json.loads(output.read_text(encoding="utf-8"))

    assert event["request_id"]
    assert event["endpoint_id"] == "read_account_summary"
    assert event["header_result"] == "filtered"
