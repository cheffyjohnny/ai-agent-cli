from __future__ import annotations

import sqlite3

# Small fixed reference dataset, seeded into a real SQLite DB (in-memory) so
# the lookup is an actual SQL query — not a python dict pretending to be a
# database — while staying free of any external API dependency or key.
_COUNTRIES = [
    ("South Korea", "Seoul", 51_780_000),
    ("United States", "Washington, D.C.", 334_900_000),
    ("Japan", "Tokyo", 123_300_000),
    ("France", "Paris", 68_170_000),
    ("Brazil", "Brasília", 216_400_000),
    ("Germany", "Berlin", 83_800_000),
    ("Canada", "Ottawa", 40_100_000),
    ("Australia", "Canberra", 26_600_000),
]


class KnowledgeBase:
    def __init__(self):
        self._conn = sqlite3.connect(":memory:")
        self._conn.execute(
            "CREATE TABLE countries (name TEXT, capital TEXT, population INTEGER)"
        )
        self._conn.executemany(
            "INSERT INTO countries (name, capital, population) VALUES (?, ?, ?)",
            _COUNTRIES,
        )
        self._conn.commit()

    def lookup_country(self, name: str) -> dict | None:
        row = self._conn.execute(
            "SELECT name, capital, population FROM countries WHERE lower(name) = lower(?)",
            (name.strip(),),
        ).fetchone()
        if row is None:
            return None
        return {"name": row[0], "capital": row[1], "population": row[2]}

    def close(self) -> None:
        self._conn.close()
