from __future__ import annotations

from .agent_client import AgentClient
from .tool_registry import ToolRegistry


class AgentUnavailableError(RuntimeError):
    pass


class Agent:
    """Runs the call model -> execute tool -> feed result back -> repeat
    loop. This loop, not any single API call, is what "agent" means here:
    the model can chain multiple tool calls before giving a final answer
    (e.g. look up a country's population, then do arithmetic on it)."""

    def __init__(self, agent_client: AgentClient, tool_registry: ToolRegistry, max_iterations: int = 6):
        self.agent_client = agent_client
        self.tool_registry = tool_registry
        self.max_iterations = max_iterations

    def ask(self, question: str) -> str:
        contents: list[dict] = [{"role": "user", "parts": [{"text": question}]}]
        tools = self.tool_registry.declarations()

        for _ in range(self.max_iterations):
            reply = self.agent_client.send(contents, tools)
            if reply is None:
                raise AgentUnavailableError(
                    "Failed to get a response from the model — check GEMINI_API_KEY and try again."
                )

            if reply.function_call is None:
                return reply.text or ""

            call = reply.function_call
            result = self.tool_registry.call(call.name, call.args)

            contents.append(
                {"role": "model", "parts": [{"functionCall": {"name": call.name, "args": call.args}}]}
            )
            contents.append(
                {"role": "user", "parts": [{"functionResponse": {"name": call.name, "response": result}}]}
            )

        raise AgentUnavailableError(
            f"Agent exceeded max iterations ({self.max_iterations}) without reaching a final answer."
        )
