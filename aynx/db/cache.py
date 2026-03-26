"""SQLite cache helpers using aiosqlite.

Provides local caching for quotes, positions, and account data
so the UI can display stale data while reconnecting to IB.
"""

from __future__ import annotations

import aiosqlite
from pathlib import Path

DB_PATH = Path(__file__).parent / "aynx_cache.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS quotes (
    symbol TEXT PRIMARY KEY,
    last REAL,
    bid REAL,
    ask REAL,
    high REAL,
    low REAL,
    open REAL,
    close REAL,
    volume INTEGER,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS positions (
    symbol TEXT PRIMARY KEY,
    quantity REAL,
    avg_cost REAL,
    last_price REAL,
    currency TEXT DEFAULT 'USD',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS account (
    key TEXT PRIMARY KEY,
    value REAL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""


async def init_db() -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript(SCHEMA)
        await db.commit()


async def upsert_quote(symbol: str, **kwargs) -> None:
    cols = ", ".join(kwargs.keys())
    placeholders = ", ".join("?" for _ in kwargs)
    values = list(kwargs.values())
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            f"INSERT OR REPLACE INTO quotes (symbol, {cols}) VALUES (?, {placeholders})",
            [symbol, *values],
        )
        await db.commit()


async def get_cached_quotes() -> list[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM quotes") as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
