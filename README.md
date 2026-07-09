# Think-With-MCPs

Python CLI skeleton for a terminal assistant that:

- uses the **web** as its information source,
- can route tool actions to **MCP servers**,
- does **not** require AI API keys,
- does **not** use a local model,
- supports two modes: `lite` and `thinking`.

## Features in this skeleton

- Clean package layout under `src/think_with_mcps/`
- CLI entrypoint: `think-with-mcps`
- Mode selection (`lite` vs `thinking`)
- JSON configuration for MCP servers and non-AI API keys
- Starter components for:
  - MCP client/connection management (`mcp.py`)
  - Web retrieval (`web.py`)
  - Multi-source consensus (`consensus.py`)
  - Agent orchestration and routing (`agent.py`)

## Quick start

```bash
cd /home/runner/work/Think-With-MCPs/Think-With-MCPs
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

Run a question:

```bash
think-with-mcps --mode lite "how to configure an MCP server"
```

Thinking mode runs broader retrieval and consensus:

```bash
think-with-mcps --mode thinking "best practices for MCP tool routing"
```

## Tool-routing placeholder

Use the `tool:` prefix to route to MCP tool handling placeholder logic:

```bash
think-with-mcps "tool:filesystem/read_file /tmp/example.txt"
```

> TODO: replace placeholder `MCPClientManager.call_tool(...)` with a real MCP session/client transport.

## Configuration

Copy and edit the example config:

```bash
cp config.example.json ~/.config/think-with-mcps/config.json
```

Or pass a file directly:

```bash
think-with-mcps --config /absolute/path/to/config.json "your question"
```

Config shape:

- `mcp_servers`: MCP server definitions (stdio/http placeholders)
- `web`: web retrieval settings (currently DuckDuckGo instant answer endpoint)
- `api_keys`: non-AI API keys (e.g. search APIs). Stored for integrations, not used by any AI model.

## Development

Run unit tests:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Design notes

- When the agent does not know something, it searches the web.
- It compares retrieved snippets and returns a consensus candidate.
- In `thinking` mode it checks more sources before returning.
- MCP tool execution is routed through a dedicated manager so live MCP integration can be added without changing CLI contracts.
