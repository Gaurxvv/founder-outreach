"""SQLite database initialization and connection helpers."""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Iterator

from dotenv import load_dotenv

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = ROOT_DIR / "data" / "proof.db"


def get_db_path() -> Path:
    """Return the configured SQLite database path."""
    env_path = os.getenv("DATABASE_PATH")
    if not env_path:
        return DEFAULT_DB_PATH
    p = Path(env_path)
    return p if p.is_absolute() else ROOT_DIR / p


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    """Open a SQLite connection with row_factory and foreign keys enabled."""
    path = db_path or get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(conn: sqlite3.Connection | None = None) -> None:
    """Create all required tables if they do not exist."""
    own_conn = conn is None
    if own_conn:
        conn = get_connection()
    assert conn is not None

    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS startups (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            domain TEXT NOT NULL,
            sector TEXT NOT NULL,
            stage TEXT NOT NULL,
            city TEXT NOT NULL,
            description TEXT NOT NULL,
            why_work_here TEXT NOT NULL,
            source_url TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS founders (
            id INTEGER PRIMARY KEY,
            startup_id INTEGER NOT NULL REFERENCES startups(id) ON DELETE CASCADE,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            college TEXT NOT NULL,
            past_companies TEXT NOT NULL DEFAULT '[]',
            skills TEXT NOT NULL DEFAULT '',
            bio TEXT NOT NULL DEFAULT '',
            source_url TEXT NOT NULL,
            email TEXT DEFAULT '',
            email_status TEXT NOT NULL DEFAULT 'unverified'
                CHECK (email_status IN ('confirmed', 'likely', 'unverified')),
            email_source TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS user_profile (
            id INTEGER PRIMARY KEY,
            education TEXT NOT NULL DEFAULT '[]',
            companies TEXT NOT NULL DEFAULT '[]',
            skills TEXT NOT NULL DEFAULT '[]',
            interests TEXT NOT NULL DEFAULT '[]',
            raw_cv_text TEXT NOT NULL DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS matches (
            user_id INTEGER NOT NULL REFERENCES user_profile(id) ON DELETE CASCADE,
            founder_id INTEGER NOT NULL REFERENCES founders(id) ON DELETE CASCADE,
            score REAL NOT NULL,
            reasons TEXT NOT NULL DEFAULT '[]',
            PRIMARY KEY (user_id, founder_id)
        );

        CREATE TABLE IF NOT EXISTS outreach (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            founder_id INTEGER NOT NULL REFERENCES founders(id) ON DELETE CASCADE,
            subject TEXT NOT NULL,
            body TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'drafted'
                CHECK (status IN ('drafted', 'sent', 'replied', 'followup')),
            sent_at TEXT DEFAULT NULL,
            notes TEXT DEFAULT ''
        );

        CREATE INDEX IF NOT EXISTS idx_founders_startup_id ON founders(startup_id);
        CREATE INDEX IF NOT EXISTS idx_founders_email_status ON founders(email_status);
        CREATE INDEX IF NOT EXISTS idx_outreach_founder_id ON outreach(founder_id);
        """
    )
    conn.commit()
    if own_conn:
        conn.close()


def db_session() -> Iterator[sqlite3.Connection]:
    """FastAPI dependency yielding a SQLite connection."""
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()
