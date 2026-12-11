"""MCP tool registration across FastMCP majors.

FastMCP 4 dropped the ``server.tool(fn, name=...)`` call form in favour of a
decorator factory plus ``add_tool``. ``distill_align.serve._register_tool``
tries every known form; these tests pin that behaviour without needing the
optional ``fastmcp`` extra installed.
"""

from __future__ import annotations

import importlib.util

import pytest

from distill_align.serve import MCP_TOOLS, _register_tool, create_mcp_server


class _FakeServer:
    """Minimal stand-in exposing one of the three known registration forms."""

    def __init__(self, form: str) -> None:
        self.form = form
        self.registered: dict[str, object] = {}

    def add_tool(self, fn, name=None, description=None):  # noqa: ANN001
        if self.form != "add_tool":
            raise AttributeError("add_tool")
        self.registered[name] = fn

    def tool(self, *args, **kwargs):  # noqa: ANN002, ANN003
        if self.form == "decorator":
            name = kwargs.get("name")

            def decorate(fn):  # noqa: ANN001, ANN202
                self.registered[name] = fn
                return fn

            return decorate
        if self.form == "call" and args:
            fn = args[0]
            self.registered[kwargs.get("name")] = fn
            return fn
        raise TypeError("unsupported tool() form")


@pytest.mark.parametrize("form", ["add_tool", "decorator", "call"])
def test_register_tool_supports_every_form(form: str):
    server = _FakeServer(form)
    _register_tool(server, "ingest", MCP_TOOLS["ingest"])
    assert server.registered["ingest"] is MCP_TOOLS["ingest"]


def test_mcp_tools_are_the_documented_set():
    assert set(MCP_TOOLS) == {"ingest", "evaluate", "export"}
    for name, fn in MCP_TOOLS.items():
        assert callable(fn), name
        assert fn.__doc__, f"{name} needs a docstring for the MCP tool description"


def test_create_mcp_server_asks_for_the_mcp_extra():
    if importlib.util.find_spec("fastmcp") or importlib.util.find_spec("mcp"):
        pytest.skip("an MCP server library is installed")
    with pytest.raises(ImportError, match=r"distill-align\[mcp\]"):
        create_mcp_server()
