"""Tests for Phase 1: CSV validation and SQLite seeding."""

from pathlib import Path
import json

from backend.db import get_connection
from data.seed import seed_database


def test_seed_database_loads_startups_and_founders(tmp_path: Path) -> None:
    db_file = tmp_path / "test_proof.db"
    s_count, f_count = seed_database(db_path=db_file)

    assert 100 <= s_count <= 160
    assert f_count >= s_count

    conn = get_connection(db_file)
    try:
        startups = conn.execute("SELECT * FROM startups").fetchall()
        founders = conn.execute("SELECT * FROM founders").fetchall()

        assert len(startups) == s_count
        assert len(founders) == f_count

        for row in startups:
            assert row["source_url"].startswith("http")
            assert row["domain"]

        for row in founders:
            assert row["source_url"].startswith("http")
            companies = json.loads(row["past_companies"])
            assert isinstance(companies, list)
            assert row["email_status"] in {"confirmed", "likely", "unverified"}
    finally:
        conn.close()
