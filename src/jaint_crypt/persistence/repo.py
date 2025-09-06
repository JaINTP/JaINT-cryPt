"""SQLite persistence for JaiNT-cryPt history."""

from __future__ import annotations

import atexit
import sqlite3
import time
from contextlib import contextmanager, nullcontext
from pathlib import Path
from typing import Iterator, Optional, Sequence, Tuple

from ..util.xdg import data_home

DB_PATH: Path = data_home() / "history.db"

_CONN: sqlite3.Connection | None = None


def ensure_db() -> sqlite3.Connection:
    """Create the database file and history table if needed."""
    global _CONN
    if _CONN is None:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        _CONN = sqlite3.connect(str(DB_PATH))
        _CONN.execute(
            """CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts INTEGER NOT NULL,
                mode TEXT NOT NULL,         -- encode | decode
                op_key TEXT NOT NULL,       -- e.g. url
                op_label TEXT NOT NULL,     -- human label
                input TEXT NOT NULL,
                output TEXT NOT NULL,
                name TEXT,
                tag TEXT
            )"""
        )
        _CONN.commit()
    return _CONN


@contextmanager
def db_conn(conn: Optional[sqlite3.Connection] = None) -> Iterator[sqlite3.Connection]:
    """Context manager yielding a database connection."""
    if conn is None:
        conn = ensure_db()
    yield conn


def close_db() -> None:
    """Close the cached database connection."""
    global _CONN
    if _CONN is not None:
        _CONN.close()
        _CONN = None


atexit.register(close_db)


def insert_rows(
    rows: Sequence[Tuple[str, str, str, str, str, Optional[str], Optional[str]]],
    conn: Optional[sqlite3.Connection] = None,
) -> None:
    """Insert multiple history rows."""

    ts = int(time.time())

    def _insert(c: sqlite3.Connection) -> None:
        c.executemany(
            "INSERT INTO history (ts, mode, op_key, op_label, input, output, name, tag) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            ((ts, m, k, label, i, o, n, g) for (m, k, label, i, o, n, g) in rows),
        )
        c.commit()

    with db_conn() if conn is None else nullcontext(conn) as c:
        _insert(c)


def recent(limit: int = 250, conn: Optional[sqlite3.Connection] = None):
    """Yield the most recent history rows."""

    def _recent(c: sqlite3.Connection):
        cur = c.execute(
            "SELECT id, ts, mode, op_key, op_label, input, output, name, tag "
            "FROM history ORDER BY id DESC LIMIT ?",
            (limit,),
        )
        for row in cur:
            yield row

    if conn is None:
        with db_conn() as c:
            yield from _recent(c)
    else:
        yield from _recent(conn)


def update_meta(
    row_id: int,
    name: Optional[str],
    tag: Optional[str],
    conn: Optional[sqlite3.Connection] = None,
) -> None:
    """Update name and tag columns for a history row."""

    def _update(c: sqlite3.Connection) -> None:
        if name is not None:
            c.execute("UPDATE history SET name=? WHERE id=?", (name, row_id))
        if tag is not None:
            c.execute("UPDATE history SET tag=? WHERE id=?", (tag, row_id))
        c.commit()

    with db_conn() if conn is None else nullcontext(conn) as c:
        _update(c)
