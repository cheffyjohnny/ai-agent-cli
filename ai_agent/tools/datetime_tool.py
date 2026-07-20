from __future__ import annotations

from datetime import datetime, timezone
from typing import Callable

Clock = Callable[[], datetime]


def get_current_datetime(clock: Clock = lambda: datetime.now(timezone.utc)) -> str:
    """Returns the current UTC date/time in ISO 8601 — the whole reason this
    tool exists is that the model's training data has a knowledge cutoff and
    genuinely cannot know "today's" date on its own."""
    return clock().isoformat()
