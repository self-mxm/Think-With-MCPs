from __future__ import annotations

import asyncio
from dataclasses import dataclass
from enum import StrEnum

from .config import AgentConfig
from .consensus import ConsensusAnswer, choose_consensus
from .mcp import MCPClientManager
from .web import SearchResult, WebRetriever


class Mode(StrEnum):
    LITE = "lite"
    THINKING = "thinking"


@dataclass(slots=True)
class AgentResponse:
    mode: Mode
    query: str
    answer: str
    confidence: float
    sources: list[str]
    notes: list[str]


class ThinkWithMCPsAgent:
    def __init__(self, config: AgentConfig, mode: Mode = Mode.LITE) -> None:
        self.config = config
        self.mode = mode
        self.web = WebRetriever()
        self.mcp = MCPClientManager(config.mcp_servers)

    async def run_async(self, query: str) -> AgentResponse:
        notes: list[str] = []
        max_results = 3 if self.mode == Mode.LITE else 8

        if query.startswith("tool:"):
            notes.append("Routing request to MCP tool execution.")
            payload = query[len("tool:") :].strip()
            parts = payload.split(maxsplit=1)
            if len(parts) < 2 or "/" not in parts[0]:
                return AgentResponse(
                    mode=self.mode,
                    query=query,
                    answer="Usage: tool:<server>/<tool> <input>",
                    confidence=0.0,
                    sources=[],
                    notes=notes,
                )
            server, tool = parts[0].split("/", maxsplit=1)
            try:
                result = await self.mcp.call_tool(server, tool, parts[1])
            except ValueError as error:
                return AgentResponse(
                    mode=self.mode,
                    query=query,
                    answer=str(error),
                    confidence=0.0,
                    sources=[],
                    notes=notes,
                )
            return AgentResponse(
                mode=self.mode,
                query=query,
                answer=result.output,
                confidence=0.4, # Placeholder confidence, could be improved
                sources=[],
                notes=notes,
            )

        notes.append("Searching web because no AI model is used in this skeleton.")
        results = await self.web.search(query, max_results=max_results)
        consensus: ConsensusAnswer = choose_consensus(results)

        if self.mode == Mode.THINKING:
            notes.append(
                "Thinking mode enabled: widened search window and consensus comparison."
            )

        return AgentResponse(
            mode=self.mode,
            query=query,
            answer=consensus.answer,
            confidence=consensus.confidence,
            sources=consensus.supporting_sources,
            notes=notes,
        )

    async def close(self) -> None:
        await self.mcp.close()

def format_response(response: AgentResponse) -> str:
    lines = [
        f"mode: {response.mode.value}",
        f"query: {response.query}",
        f"answer: {response.answer}",
        f"confidence: {response.confidence}",
    ]
    if response.sources:
        lines.append("sources:")
        lines.extend(f"- {source}" for source in response.sources)
    if response.notes:
        lines.append("notes:")
        lines.extend(f"- {note}" for note in response.notes)
    return "\n".join(lines)
