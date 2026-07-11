from __future__ import annotations

import asyncio
from dataclasses import dataclass

from mcp.client.session import ClientSession
from mcp.client.session_group import ClientSessionGroup
from mcp.client.session_group import StdioServerParameters, SseServerParameters, StreamableHttpParameters

from .config import MCPServerConfig


@dataclass(slots=True)
class MCPToolResult:
    server: str
    tool: str
    output: str


class MCPClientManager:
    """Manages MCP client sessions and tool execution."""

    def __init__(self, servers: list[MCPServerConfig]) -> None:
        self._server_configs = {server.name: server for server in servers}
        server_params_list = []
        for s in servers:
            if s.transport == "stdio":
                server_params_list.append(StdioServerParameters(
                    name=s.name,
                    command=s.command,
                    args=s.args,
                ))
            elif s.transport == "sse":
                server_params_list.append(SseServerParameters(
                    name=s.name,
                    url=s.url,
                    headers=s.headers,
                ))
            elif s.transport == "streamable_http":
                server_params_list.append(StreamableHttpParameters(
                    name=s.name,
                    url=s.url,
                    headers=s.headers,
                ))
            else:
                raise ValueError(f"Unsupported MCP server transport: {s.transport}")

        self._session_group = ClientSessionGroup(server_params_list)

    async def _get_session(self, server_name: str) -> ClientSession:
        if server_name not in self._server_configs:
            raise ValueError(f"Unknown MCP server: {server_name}")
        return await self._session_group.get_session(server_name)

    async def list_servers(self) -> list[str]:
        return sorted(self._server_configs.keys())

    async def call_tool(self, server_name: str, tool_name: str, tool_input: str) -> MCPToolResult:
        session = await self._get_session(server_name)
        try:
            # The MCP SDK's call_tool expects arguments as a dict
            output = await session.call_tool(tool_name, arguments={"input": tool_input})
            return MCPToolResult(
                server=server_name,
                tool=tool_name,
                output=output if isinstance(output, str) else str(output),
            )
        except Exception as e:
            return MCPToolResult(
                server=server_name,
                tool=tool_name,
                output=f"Error calling tool {tool_name} on {server_name}: {e}",
            )

    async def close(self) -> None:
        await self._session_group.aclose()
