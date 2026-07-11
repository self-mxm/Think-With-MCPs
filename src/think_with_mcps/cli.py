from __future__ import annotations

import argparse
import asyncio

from .agent import Mode, ThinkWithMCPsAgent, format_response
from .config import load_config


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="think-with-mcps",
        description="Terminal assistant skeleton using MCP tools and web retrieval.",
    )
    parser.add_argument("query", nargs="+", help="Question or task for the agent")
    parser.add_argument(
        "--mode",
        default=Mode.LITE,
        choices=[Mode.LITE.value, Mode.THINKING.value],
        help="Agent behavior mode: lite (fast) or thinking (deeper checks)",
    )
    parser.add_argument(
        "--config",
        default=None,
        help="Path to JSON config file for MCP servers and non-AI API keys",
    )
    return parser


async def async_main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    config = load_config(args.config)
    agent = ThinkWithMCPsAgent(config=config, mode=Mode(args.mode))
    query = " ".join(args.query)
    try:
        response = await agent.run_async(query)
        print(format_response(response))
    finally:
        await agent.close()
    return 0


def main() -> int:
    return asyncio.run(async_main())


if __name__ == "__main__":
    raise SystemExit(main())
