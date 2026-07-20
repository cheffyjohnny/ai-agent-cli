from __future__ import annotations

from datetime import datetime, timezone

from ai_agent.tools.datetime_tool import get_current_datetime


def test_uses_injected_clock():
    fixed = datetime(2026, 7, 20, 12, 0, 0, tzinfo=timezone.utc)
    assert get_current_datetime(clock=lambda: fixed) == fixed.isoformat()


def test_default_clock_returns_iso_string():
    result = get_current_datetime()
    # Should parse back cleanly as a real ISO 8601 timestamp.
    datetime.fromisoformat(result)
