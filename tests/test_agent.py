import unittest

from think_with_mcps.agent import Mode, ThinkWithMCPsAgent
from think_with_mcps.config import AgentConfig, MCPServerConfig


class AgentTests(unittest.TestCase):
    def test_tool_query_routes_to_mcp_placeholder(self) -> None:
        config = AgentConfig(mcp_servers=[MCPServerConfig(name="filesystem")])
        agent = ThinkWithMCPsAgent(config=config, mode=Mode.LITE)

        response = agent.run("tool:filesystem/read_file /tmp/example.txt")

        self.assertIn("TODO: MCP tool execution not yet integrated", response.answer)
        self.assertEqual(response.confidence, 0.4)

    def test_tool_query_returns_error_for_unknown_server(self) -> None:
        agent = ThinkWithMCPsAgent(config=AgentConfig(), mode=Mode.LITE)

        response = agent.run("tool:filesystem/read_file /tmp/example.txt")

        self.assertEqual(response.answer, "Unknown MCP server: filesystem")
        self.assertEqual(response.confidence, 0.0)

    def test_tool_query_without_input_returns_usage(self) -> None:
        config = AgentConfig(mcp_servers=[MCPServerConfig(name="filesystem")])
        agent = ThinkWithMCPsAgent(config=config, mode=Mode.LITE)

        response = agent.run("tool:filesystem/read_file")

        self.assertEqual(response.answer, "Usage: tool:<server>/<tool> <input>")
        self.assertEqual(response.confidence, 0.0)


if __name__ == "__main__":
    unittest.main()
