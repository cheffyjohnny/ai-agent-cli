from __future__ import annotations

from ai_agent.tools.knowledge_base import KnowledgeBase


def test_lookup_known_country():
    kb = KnowledgeBase()
    result = kb.lookup_country("France")
    assert result == {"name": "France", "capital": "Paris", "population": 68_170_000}
    kb.close()


def test_lookup_is_case_insensitive():
    kb = KnowledgeBase()
    assert kb.lookup_country("france")["capital"] == "Paris"
    kb.close()


def test_lookup_unknown_country_returns_none():
    kb = KnowledgeBase()
    assert kb.lookup_country("Narnia") is None
    kb.close()
