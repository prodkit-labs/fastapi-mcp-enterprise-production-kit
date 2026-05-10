from prodkit_fastapi_mcp.registry import RegistryError, get_endpoint, list_tools


def test_registry_lists_tools() -> None:
    tools = list_tools()

    assert len(tools) == 3
    assert {tool["required_scope"] for tool in tools} == {
        "account:read",
        "docs:search",
        "support:write",
    }


def test_unknown_endpoint_is_denied() -> None:
    try:
        get_endpoint("unknown")
    except RegistryError as exc:
        assert str(exc) == "endpoint_not_registered"
    else:
        raise AssertionError("unknown endpoint was accepted")
