# Header Allow-List

The local demo forwards only:

- `x-request-id`
- `x-tenant-id`

It blocks authorization-like and session-like headers. Production systems should
review every forwarded header because remote MCP serving changes the trust
boundary.
