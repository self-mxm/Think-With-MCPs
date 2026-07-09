from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class MCPServerConfig:
    name: str
    transport: str = "stdio"
    command: str | None = None
    args: list[str] = field(default_factory=list)
    url: str | None = None
    headers: dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class AgentConfig:
    mcp_servers: list[MCPServerConfig] = field(default_factory=list)
    web: dict[str, str] = field(default_factory=dict)
    api_keys: dict[str, str] = field(default_factory=dict)


def _expand_env(value: str) -> str:
    return os.path.expandvars(value)


def default_config_path() -> Path:
    return Path.home() / ".config" / "think-with-mcps" / "config.json"


def load_config(path: str | Path | None = None) -> AgentConfig:
    target = Path(path).expanduser() if path else default_config_path()
    if not target.exists():
        return AgentConfig()

    data = json.loads(target.read_text(encoding="utf-8"))
    servers = [MCPServerConfig(**item) for item in data.get("mcp_servers", [])]
    web = {k: _expand_env(str(v)) for k, v in data.get("web", {}).items()}
    api_keys = {k: _expand_env(str(v)) for k, v in data.get("api_keys", {}).items()}
    return AgentConfig(mcp_servers=servers, web=web, api_keys=api_keys)
