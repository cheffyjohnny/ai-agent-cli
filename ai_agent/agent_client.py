from __future__ import annotations

import time
from abc import ABC, abstractmethod
from dataclasses import dataclass

import requests

GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta/models"

# Primary -> fallback order. Verified against
# https://ai.google.dev/gemini-api/docs/models before picking these: the
# Gemini 2.0 generation has been shut down, so unlike the sibling
# word-chain-game-with-ai-cli project (which still lists gemini-2.0-flash),
# this list only uses currently active, non-deprecated models.
MODELS = ["gemini-3.5-flash", "gemini-2.5-flash", "gemini-2.5-flash-lite"]


@dataclass
class FunctionCall:
    name: str
    args: dict


@dataclass
class AgentReply:
    text: str | None
    function_call: FunctionCall | None


class AgentClient(ABC):
    """Abstraction over one turn of a Gemini function-calling conversation
    — mirrors the AiClient/EmbeddingClient/GenerationClient pattern used in
    the sibling portfolio projects, swappable for a scripted stub in tests."""

    @abstractmethod
    def send(self, contents: list[dict], tools: list[dict]) -> AgentReply | None: ...


class GeminiAgentClient(AgentClient):
    def __init__(self, api_key: str):
        self.api_key = api_key

    def send(self, contents: list[dict], tools: list[dict]) -> AgentReply | None:
        body = {
            "contents": contents,
            "tools": [{"functionDeclarations": tools}],
        }

        for model in MODELS:
            for attempt in range(2):
                try:
                    res = requests.post(
                        f"{GEMINI_BASE}/{model}:generateContent",
                        params={"key": self.api_key},
                        json=body,
                        timeout=20,
                    )
                except requests.RequestException:
                    return None

                if res.status_code == 503:
                    if attempt == 0:
                        time.sleep(1.5)
                        continue
                    break

                if not res.ok:
                    break

                return self._parse(res.json())

        return None

    def _parse(self, data: dict) -> AgentReply | None:
        try:
            parts = data["candidates"][0]["content"]["parts"]
        except (KeyError, IndexError):
            return None

        for part in parts:
            if "functionCall" in part:
                call = part["functionCall"]
                return AgentReply(
                    text=None,
                    function_call=FunctionCall(name=call["name"], args=call.get("args", {})),
                )

        text = "".join(part.get("text", "") for part in parts).strip()
        return AgentReply(text=text, function_call=None)
