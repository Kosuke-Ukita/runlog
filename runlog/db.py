"""Tiny SQLite-backed storage layer for runlog."""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_DB_PATH = Path(".runlog/runs.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    id TEXT PRIMARY KEY,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS metrics (
    run_id TEXT NOT NULL,
    step TEXT NOT NULL,
    key TEXT NOT NULL,
    value TEXT NOT NULL,
    FOREIGN KEY (run_id) REFERENCES runs(id)
);
"""


@dataclass
class MetricRow:
    run_id: str
    step: str
    key: str
    value: str


def connect(db_path: Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA)
    return conn


def init_db(db_path: Path = DEFAULT_DB_PATH) -> None:
    connect(db_path).close()


def ensure_run(conn: sqlite3.Connection, run_id: str) -> None:
    cur = conn.execute("SELECT 1 FROM runs WHERE id = ?", (run_id,))
    if cur.fetchone() is None:
        conn.execute(
            "INSERT INTO runs (id, created_at) VALUES (?, ?)",
            (run_id, datetime.now(timezone.utc).isoformat()),
        )
        conn.commit()


def log_metric(conn: sqlite3.Connection, run_id: str, step: int, key: str, value) -> None:
    ensure_run(conn, run_id)
    conn.execute(
        "INSERT INTO metrics (run_id, step, key, value) VALUES (?, ?, ?, ?)",
        (run_id, str(step), key, str(value)),
    )
    conn.commit()


def list_runs(conn: sqlite3.Connection) -> list[tuple[str, str]]:
    cur = conn.execute("SELECT id, created_at FROM runs ORDER BY created_at")
    return cur.fetchall()


def get_metrics(conn: sqlite3.Connection, run_id: str) -> list[MetricRow]:
    # NOTE: step is stored as TEXT, so this ORDER BY sorts lexicographically
    # ("1", "10", "2", ...) instead of numerically. See issue #3.
    cur = conn.execute(
        "SELECT run_id, step, key, value FROM metrics WHERE run_id = ? ORDER BY step",
        (run_id,),
    )
    return [MetricRow(*row) for row in cur.fetchall()]


def export_csv(conn: sqlite3.Connection, run_id: str) -> str:
    """Export a run's metrics as CSV text."""
    rows = get_metrics(conn, run_id)
    # NOTE: naive string join, does not escape commas inside values.
    # A note like "loss spike, restarted from checkpoint" will corrupt the
    # column count. See issue #1.
    lines = ["run_id,step,key,value"]
    for r in rows:
        lines.append(f"{r.run_id},{r.step},{r.key},{r.value}")
    return "\n".join(lines) + "\n"


def latest_value(conn: sqlite3.Connection, run_id: str, key: str) -> str | None:
    rows = [r for r in get_metrics(conn, run_id) if r.key == key]
    if not rows:
        return None
    return rows[-1].value


def compare_runs(conn: sqlite3.Connection, run_a: str, run_b: str) -> dict[str, tuple[str | None, str | None]]:
    """Compare the latest value of every metric seen in either run.

    Returns a dict: key -> (value_in_a, value_in_b). Either value may be
    None if that run never logged that metric.
    """
    keys = {r.key for r in get_metrics(conn, run_a)} | {r.key for r in get_metrics(conn, run_b)}
    return {key: (latest_value(conn, run_a, key), latest_value(conn, run_b, key)) for key in keys}
