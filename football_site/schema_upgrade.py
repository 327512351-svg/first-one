from __future__ import annotations

from sqlalchemy import text

from .db import db


def ensure_schema_upgrades() -> None:
    """
    Lightweight SQLite schema upgrades (since we intentionally avoid Alembic for MVP).
    Safe to call repeatedly.
    """
    _ensure_column("fs_sources", "last_warning", "TEXT")


def _ensure_column(table: str, column: str, coltype_sql: str) -> None:
    conn = db.session.connection()
    cols = conn.execute(text(f"PRAGMA table_info({table})")).fetchall()
    existing = {row[1] for row in cols}  # row[1] is name
    if column in existing:
        return
    conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {coltype_sql}"))
    db.session.commit()


