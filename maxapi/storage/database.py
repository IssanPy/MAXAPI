"""SQLite engine setup for MAXAPI.

- WAL mode is set *once at database creation*, not on every connection
  (M1 review flagged journal_mode=WAL per-connect as wasteful; WAL is a
  database-level setting).
- Foreign keys are enabled per connection (SQLite default is OFF).
- synchronous=NORMAL is a per-connection pragma; safe with WAL.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from maxapi.core.exceptions import StorageError


def _enable_wal_once(db_path: Path) -> None:
    """Set journal_mode=WAL on the database file itself, once."""
    conn = sqlite3.connect(str(db_path))
    try:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.commit()
    finally:
        conn.close()


def open_engine(db_path: Path) -> Engine:
    """Open a SQLAlchemy engine for `db_path`, creating it if needed.

    Ensures the database file exists and has WAL enabled before returning.
    """
    try:
        db_path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise StorageError(f"cannot prepare database directory: {exc}") from exc

    if not db_path.exists():
        try:
            db_path.touch()
        except OSError as exc:
            raise StorageError(f"cannot create database file: {exc}") from exc

    # WAL is a DB-level setting; set it once here.
    _enable_wal_once(db_path)

    engine = create_engine(f"sqlite:///{db_path}", future=True, echo=False)

    @event.listens_for(engine, "connect")
    def _pragmas(dbapi_connection, _):
        cur = dbapi_connection.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.execute("PRAGMA synchronous=NORMAL")
        cur.close()

    return engine


def make_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, expire_on_commit=False, class_=Session)
