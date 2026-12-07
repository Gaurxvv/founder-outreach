"""Optional non-blocking sync from SQLite to Supabase PostgREST."""

from __future__ import annotations

import json
import os
import sqlite3
from typing import Any

import httpx


def _supabase_config() -> tuple[str, dict[str, str]] | None:
    url = (
        os.getenv("SUPABASE_URL") or os.getenv("NEXT_PUBLIC_SUPABASE_URL") or ""
    ).strip().rstrip("/")
    key = (
        os.getenv("SUPABASE_SECRET_KEY")
        or os.getenv("SUPABASE_SERVICE_ROLE_KEY")
        or os.getenv("SUPABASE_PUBLISHABLE_KEY")
        or os.getenv("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY")
        or ""
    ).strip()
    if not url or not key:
        return None
    headers = {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Prefer": "resolution=merge-duplicates",
    }
    return url, headers


def upsert_supabase(table: str, rows: list[dict[str, Any]]) -> bool:
    """Upsert rows to Supabase PostgREST. Returns True on success, False otherwise."""
    cfg = _supabase_config()
    if not cfg or not rows:
        return False
    url, headers = cfg
    try:
        with httpx.Client(timeout=15.0) as client:
            resp = client.post(f"{url}/rest/v1/{table}", headers=headers, json=rows)
            return 200 <= resp.status_code < 300
    except Exception:
        return False


def sync_profile_to_supabase(profile: dict[str, Any]) -> bool:
    """Sync user_profile row to Supabase."""
    return upsert_supabase("user_profile", [profile])


def sync_matches_to_supabase(matches: list[dict[str, Any]]) -> bool:
    """Sync ranked matches for a user to Supabase."""
    rows = [
        {
            "user_id": m["user_id"],
            "founder_id": m["founder_id"],
            "score": m["score"],
            "reasons": m["reasons"],
        }
        for m in matches
    ]
    return upsert_supabase("matches", rows)


def sync_outreach_row_to_supabase(conn: sqlite3.Connection, outreach_id: int) -> bool:
    """Sync a single outreach row from SQLite to Supabase."""
    row = conn.execute("SELECT * FROM outreach WHERE id = ?", (outreach_id,)).fetchone()
    if not row:
        return False
    return upsert_supabase("outreach", [dict(row)])


def sync_all_from_sqlite(conn: sqlite3.Connection) -> dict[str, bool]:
    """Push all startups, founders, profiles, matches, and outreach from SQLite to Supabase."""
    startups = [dict(r) for r in conn.execute("SELECT * FROM startups ORDER BY id").fetchall()]
    founders = []
    for r in conn.execute("SELECT * FROM founders ORDER BY id").fetchall():
        d = dict(r)
        d["past_companies"] = json.loads(d["past_companies"] or "[]")
        founders.append(d)

    profiles = []
    for r in conn.execute("SELECT * FROM user_profile ORDER BY id").fetchall():
        profiles.append(
            {
                "id": r["id"],
                "education": json.loads(r["education"] or "[]"),
                "companies": json.loads(r["companies"] or "[]"),
                "skills": json.loads(r["skills"] or "[]"),
                "interests": json.loads(r["interests"] or "[]"),
                "raw_cv_text": r["raw_cv_text"],
            }
        )

    matches = []
    for r in conn.execute("SELECT * FROM matches").fetchall():
        matches.append(
            {
                "user_id": r["user_id"],
                "founder_id": r["founder_id"],
                "score": r["score"],
                "reasons": json.loads(r["reasons"] or "[]"),
            }
        )

    outreach = [dict(r) for r in conn.execute("SELECT * FROM outreach ORDER BY id").fetchall()]

    return {
        "startups": upsert_supabase("startups", startups),
        "founders": upsert_supabase("founders", founders),
        "user_profile": upsert_supabase("user_profile", profiles) if profiles else True,
        "matches": upsert_supabase("matches", matches) if matches else True,
        "outreach": upsert_supabase("outreach", outreach) if outreach else True,
    }
