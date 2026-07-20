from __future__ import annotations

import os
import sys

from dotenv import load_dotenv

from .agent import Agent, AgentUnavailableError
from .agent_client import GeminiAgentClient
from .tool_registry import ToolRegistry

BANNER = """ai-agent-cli — ask a question, the agent will call real tools as needed.
Available tools: calculator, unit converter, current datetime, country lookup (capital/population).
Type 'exit' or 'quit' to leave.
"""


def main() -> None:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY is not set. Copy .env.example to .env and fill it in.", file=sys.stderr)
        sys.exit(1)

    tool_registry = ToolRegistry()
    agent = Agent(agent_client=GeminiAgentClient(api_key), tool_registry=tool_registry)

    print(BANNER)
    try:
        while True:
            try:
                question = input("> ").strip()
            except EOFError:
                break
            if not question:
                continue
            if question.lower() in ("exit", "quit"):
                break

            try:
                answer = agent.ask(question)
            except AgentUnavailableError as exc:
                print(f"[error] {exc}")
                continue
            print(answer)
    except KeyboardInterrupt:
        pass
    finally:
        tool_registry.close()


if __name__ == "__main__":
    main()
