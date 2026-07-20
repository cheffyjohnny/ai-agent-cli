from __future__ import annotations

import pytest

from ai_agent.agent import Agent, AgentUnavailableError
from ai_agent.agent_client import AgentClient, AgentReply, FunctionCall


class ScriptedAgentClient(AgentClient):
    """Returns a fixed sequence of replies, one per call to send() —
    lets a test script exactly what a multi-step tool-calling conversation
    looks like without hitting the real network."""

    def __init__(self, replies: list):
        self.replies = list(replies)
        self.calls: list[tuple[list, list]] = []

    def send(self, contents, tools):
        self.calls.append((contents, tools))
        if not self.replies:
            return None
        return self.replies.pop(0)


class ScriptedToolRegistry:
    def __init__(self, result=None):
        self.result = result if result is not None else {"result": 42}
        self.calls: list[tuple[str, dict]] = []

    def declarations(self):
        return [{"name": "dummy_tool", "description": "d", "parameters": {"type": "object", "properties": {}}}]

    def call(self, name, args):
        self.calls.append((name, args))
        return self.result

    def close(self):
        pass


def test_ask_returns_text_immediately_when_no_tool_needed():
    client = ScriptedAgentClient([AgentReply(text="The answer is 4.", function_call=None)])
    agent = Agent(client, ScriptedToolRegistry())
    assert agent.ask("what is 2 + 2?") == "The answer is 4."


def test_ask_executes_single_tool_call_then_returns_final_text():
    client = ScriptedAgentClient(
        [
            AgentReply(text=None, function_call=FunctionCall(name="calculate", args={"expression": "2+2"})),
            AgentReply(text="It's 42.", function_call=None),
        ]
    )
    registry = ScriptedToolRegistry(result={"result": 42})
    agent = Agent(client, registry)

    answer = agent.ask("what is 2 + 2?")

    assert answer == "It's 42."
    assert registry.calls == [("calculate", {"expression": "2+2"})]


def test_ask_chains_multiple_tool_calls():
    client = ScriptedAgentClient(
        [
            AgentReply(text=None, function_call=FunctionCall(name="lookup_country", args={"country": "France"})),
            AgentReply(text=None, function_call=FunctionCall(name="calculate", args={"expression": "68170000/1000"})),
            AgentReply(text="France's population is 68,170 thousand.", function_call=None),
        ]
    )
    registry = ScriptedToolRegistry()
    agent = Agent(client, registry)

    answer = agent.ask("what is France's population in thousands?")

    assert answer == "France's population is 68,170 thousand."
    assert len(registry.calls) == 2


def test_ask_raises_when_client_returns_none():
    client = ScriptedAgentClient([None])
    agent = Agent(client, ScriptedToolRegistry())
    with pytest.raises(AgentUnavailableError):
        agent.ask("anything?")


def test_ask_raises_when_max_iterations_exceeded():
    forever_calling = [
        AgentReply(text=None, function_call=FunctionCall(name="calculate", args={"expression": "1+1"}))
    ] * 10
    client = ScriptedAgentClient(forever_calling)
    agent = Agent(client, ScriptedToolRegistry(), max_iterations=3)

    with pytest.raises(AgentUnavailableError):
        agent.ask("loop forever")

    assert len(client.calls) == 3


def test_ask_feeds_function_response_back_into_contents():
    client = ScriptedAgentClient(
        [
            AgentReply(text=None, function_call=FunctionCall(name="calculate", args={"expression": "2+2"})),
            AgentReply(text="done", function_call=None),
        ]
    )
    agent = Agent(client, ScriptedToolRegistry(result={"result": 4}))
    agent.ask("what is 2 + 2?")

    second_call_contents = client.calls[1][0]
    roles = [turn["role"] for turn in second_call_contents]
    assert roles == ["user", "model", "user"]
    assert second_call_contents[-1]["parts"][0]["functionResponse"]["response"] == {"result": 4}
