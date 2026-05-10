# FastAPI MCP Enterprise Production Kit

![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-endpoint%20tools-009688)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

A local-first kit for exposing selected FastAPI endpoints as MCP-style tools
with organization-grade controls.

Most endpoint-to-tool examples focus on conversion. This repo focuses on what
teams need before exposing internal endpoints: an explicit registry, per-tool
scopes, header allow-lists, audit events, and deployment-boundary notes for
same-app and remote MCP serving.

Ships today:

- Synthetic FastAPI app and endpoint-to-tool dispatcher
- Endpoint registry with operation metadata
- Local demo tokens and per-tool scopes
- Header allow-list filtering for forwarded headers
- Audit events and JSONL fixture generation
- Same-app and remote deployment boundary docs
- Tests for registry, scopes, headers, audit, dispatcher, and HTTP endpoints
- CI, package metadata, public boundary scan, and production docs

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
pytest
python examples/local-only-demo/demo_client.py
```

Run the FastAPI app:

```bash
uvicorn prodkit_fastapi_mcp.app:app --reload
```

Create a local token:

```bash
curl -s http://127.0.0.1:8000/demo/token \
  -H 'content-type: application/json' \
  -d '{"subject_id":"local-developer","scopes":["account:read","docs:search","support:write"]}'
```

Call a registered endpoint tool:

```bash
curl -s http://127.0.0.1:8000/tools/read_account_summary \
  -H "authorization: Bearer $ACCESS_TOKEN" \
  -H 'content-type: application/json' \
  -d '{"payload":{},"headers":{"x-request-id":"req_demo","authorization":"blocked"}}'
```

## Registered Tools

| Endpoint id | Scope | Mode | Purpose |
| --- | --- | --- | --- |
| `read_account_summary` | `account:read` | same app | Read a synthetic account summary |
| `search_internal_docs` | `docs:search` | same app | Search synthetic internal docs |
| `create_support_note` | `support:write` | remote MCP | Create a synthetic support note |

## Production Guides

- [Production docs map](production/README.md)
- [Endpoint registry](production/endpoint-registry.md)
- [Scopes](production/scopes.md)
- [Header allow-list](production/header-allow-list.md)
- [Audit events](production/audit-events.md)
- [Deployment boundary](production/deployment-boundary.md)
- [Observability](production/observability.md)
- [Troubleshooting](production/troubleshooting.md)

## License

MIT
