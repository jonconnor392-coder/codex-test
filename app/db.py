from __future__ import annotations

import sqlite3
from contextlib import contextmanager

from .config import settings


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS review_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_key TEXT NOT NULL,
    item_type TEXT NOT NULL,
    item_id INTEGER NOT NULL,
    due_at TEXT NOT NULL,
    interval_days INTEGER NOT NULL,
    ease_factor REAL NOT NULL,
    UNIQUE(user_key, item_type, item_id)
);

CREATE TABLE IF NOT EXISTS review_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_key TEXT NOT NULL,
    review_item_id INTEGER NOT NULL,
    quality INTEGER NOT NULL,
    reviewed_at TEXT NOT NULL,
    next_due_at TEXT NOT NULL,
    FOREIGN KEY(review_item_id) REFERENCES review_items(id)
);
"""


@contextmanager
def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(settings.database_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(SCHEMA_SQL)
