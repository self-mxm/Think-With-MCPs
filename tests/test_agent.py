import unittest
import asyncio
from unittest.mock import AsyncMock, patch

from think_with_mcps.agent import Mode, ThinkWithMCPsAgent, AgentResponse
from think_with_mcps.config import AgentConfig, MCPServerConfig
from think_with_mcps.mcp import MCPToolResult
from think_with_mcps.web import SearchResult


class AgentTests(unittest.TestCase):
    def setUp(self) -> None:
        self.mock_mcp_manager = AsyncMock()
        self.mock_web_retriever = AsyncMock()
        self.config = AgentConfig(mcp_servers=[MCPServerConfig(name="filesystem")])

    async def _create_agent(self, mode: Mode = Mode.LITE) -> ThinkWithMCPsAgent:
        agent = ThinkWithMCPsAgent(config=self.config, mode=mode)
        agent.mcp = self.mock_mcp_manager
        agent.web = self.mock_web_retriever
        return agent

    async def test_tool_query_routes_to_mcp(self) -> None:
        agent = await self._create_agent()
        self.mock_mcp_manager.call_tool.return_value = MCPToolResult(
            server="filesystem",
            tool="read_file",
            output="file content here",
        )

        response = await agent.run_async("tool:filesystem/read_file /tmp/example.txt")

        self.mock_mcp_manager.call_tool.assert_awaited_once_with(
            "filesystem", "read_file", "/tmp/example.txt"
        )
        self.assertEqual(response.answer, "file content here")
        self.assertEqual(response.confidence, 0.4)

    async def test_tool_query_returns_error_for_unknown_server(self) -> None:
        agent = await self._create_agent()
        self.mock_mcp_manager.call_tool.side_effect = ValueError("Unknown MCP server: filesystem")

        response = await agent.run_async("tool:filesystem/read_file /tmp/example.txt")

        self.assertEqual(response.answer, "Unknown MCP server: filesystem")
        self.assertEqual(response.confidence, 0.0)

    async def test_web_search_lite_mode(self) -> None:
        agent = await self._create_agent(mode=Mode.LITE)
        self.mock_web_retriever.search.return_value = [
            SearchResult(title="Title 1", snippet="Snippet 1", url="http://example.com/1"),
            SearchResult(title="Title 2", snippet="Snippet 1", url="http://example.com/2"),
            SearchResult(title="Title 3", snippet="Snippet 3", url="http://example.com/3"),
        ]

        response = await agent.run_async("how to configure an MCP server")

        self.mock_web_retriever.search.assert_awaited_once_with(
            "how to configure an MCP server", max_results=3
        )
        self.assertIn("Snippet 1", response.answer)
        self.assertEqual(response.confidence, 0.67) # 2 out of 3 results are similar
        self.assertIn("http://example.com/1", response.sources)
        self.assertIn("http://example.com/2", response.sources)

    async def test_web_search_thinking_mode(self) -> None:
        agent = await self._create_agent(mode=Mode.THINKING)
        self.mock_web_retriever.search.return_value = [
            SearchResult(title="Title 1", snippet="Snippet 1", url="http://example.com/1"),
            SearchResult(title="Title 2", snippet="Snippet 1", url="http://example.com/2"),
            SearchResult(title="Title 3", snippet="Snippet 3", url="http://example.com/3"),
            SearchResult(title="Title 4", snippet="Snippet 4", url="http://example.com/4"),
            SearchResult(title="Title 5", snippet="Snippet 5", url="http://example.com/5"),
            SearchResult(title="Title 6", snippet="Snippet 6", url="http://example.com/6"),
            SearchResult(title="Title 7", snippet="Snippet 7", url="http://example.com/7"),
            SearchResult(title="Title 8", snippet="Snippet 8", url="http://example.com/8"),
        ]

        response = await agent.run_async("best practices for MCP tool routing")

        self.mock_web_retriever.search.assert_awaited_once_with(
            "best practices for MCP tool routing", max_results=8
        )
        self.assertIn("Snippet 1", response.answer)
        self.assertEqual(response.confidence, 0.25) # 2 out of 8 results are similar


if __name__ == "__main__":
    unittest.main()
