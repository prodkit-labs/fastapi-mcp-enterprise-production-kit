# Deployment Boundary

Same-app mounting keeps endpoint calls inside the FastAPI process.

Remote MCP serving adds network, auth, header, and logging boundaries. Before
using remote mode, review:

- token validation
- forwarded headers
- tenant context
- audit event storage
- timeout and retry behavior
