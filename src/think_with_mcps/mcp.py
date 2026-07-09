from __future__ import annotations

from dataclasses import dataclass

from .config import MCPServerConfig


@dataclass(slots=True)
class MCPToolResult:
    server: str
    tool: str
    output: str


class MCPClientManager:
    """Starter MCP manager.

    TODO: Replace placeholders with real MCP transport/session handling.
    """

    def __init__(self, servers: list[MCPServerConfig]) -> None:
        self._servers = {server.name: server for server in servers}

    def list_servers(self) -> list[str]:
        return sorted(self._servers)

    def call_tool(self, server_name: str, tool_name: str, tool_input: str) -> MCPToolResult:
        if server_name not in self._servers:
            raise ValueError(f"Unknown MCP server: {server_name}")
        return MCPToolResult(
            server=server_name,
            tool=tool_name,
            output=(
                "TODO: MCP tool execution not yet integrated. "
                f"Requested {tool_name!r} with input {tool_input!r}."
            ),
        )
