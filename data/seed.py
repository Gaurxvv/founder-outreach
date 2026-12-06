"""Seed script to load startups.csv and founders.csv into SQLite."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.db import get_connection, init_db  # noqa: E402

DATA_DIR = Path(__file__).resolve().parent
STARTUPS_CSV = DATA_DIR / "startups.csv"
FOUNDERS_CSV = DATA_DIR / "founders.csv"

SELECTION_RULE = (
    "Seed to Series B, India-first tech startups (founded 2018-2025) with strong "
    "technical or domain-expert founders in AI/DevTools, Fintech, SaaS, Climate/EV, "
    "and Consumer/Healthtech, sourced from public company pages and startup directories."
)


def seed_database(
    startups_csv: Path = STARTUPS_CSV,
    founders_csv: Path = FOUNDERS_CSV,
    db_path: Path | None = None,
) -> tuple[int, int]:
    """Load CSVs into SQLite, validating source_url on every row."""
    conn = get_connection(db_path)
    init_db(conn)

    with startups_csv.open("r", encoding="utf-8-sig", newline="") as f:
        startup_rows = list(csv.DictReader(f))

    with founders_csv.open("r", encoding="utf-8-sig", newline="") as f:
        founder_rows = list(csv.DictReader(f))

    for i, row in enumerate(startup_rows, start=1):
        if not row.get("source_url", "").strip():
            raise ValueError(f"Startup row {i} ({row.get('name')}) is missing source_url")

    for i, row in enumerate(founder_rows, start=1):
        if not row.get("source_url", "").strip():
            raise ValueError(f"Founder row {i} ({row.get('name')}) is missing source_url")
        # Validate past_companies is valid JSON list
        try:
            parsed = json.loads(row.get("past_companies", "[]") or "[]")
            if not isinstance(parsed, list):
                raise ValueError("past_companies must be a JSON array")
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Founder row {i} ({row.get('name')}) has invalid past_companies JSON: {exc}"
            ) from exc

    cur = conn.cursor()
    cur.execute("DELETE FROM outreach;")
    cur.execute("DELETE FROM matches;")
    cur.execute("DELETE FROM founders;")
    cur.execute("DELETE FROM startups;")

    for row in startup_rows:
        cur.execute(
            """
            INSERT INTO startups (
                id, name, domain, sector, stage, city, description, why_work_here, source_url
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                int(row["id"]),
                row["name"].strip(),
                row["domain"].strip(),
                row["sector"].strip(),
                row["stage"].strip(),
                row["city"].strip(),
                row["description"].strip(),
                row["why_work_here"].strip(),
                row["source_url"].strip(),
            ),
        )

    for row in founder_rows:
        status = (row.get("email_status") or "unverified").strip().lower()
        if status not in {"confirmed", "likely", "unverified"}:
            status = "unverified"
        cur.execute(
            """
            INSERT INTO founders (
                id, startup_id, name, role, college, past_companies, skills, bio,
                source_url, email, email_status, email_source
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                int(row["id"]),
                int(row["startup_id"]),
                row["name"].strip(),
                row["role"].strip(),
                row["college"].strip(),
                json.dumps(json.loads(row.get("past_companies", "[]") or "[]")),
                row.get("skills", "").strip(),
                row.get("bio", "").strip(),
                row["source_url"].strip(),
                row.get("email", "").strip(),
                status,
                row.get("email_source", "").strip(),
            ),
        )

    conn.commit()
    startup_count = cur.execute("SELECT COUNT(*) FROM startups").fetchone()[0]
    founder_count = cur.execute("SELECT COUNT(*) FROM founders").fetchone()[0]
    conn.close()
    return startup_count, founder_count


if __name__ == "__main__":
    s_count, f_count = seed_database()
    print(f"Selection Rule: {SELECTION_RULE}")
    print(f"Seeded {s_count} startups and {f_count} founders into SQLite.")
