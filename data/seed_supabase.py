"""Push all SQLite tables (startups, verified founders, profiles, matches, outreach) to Supabase."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.db import get_connection, init_db  # noqa: E402
from backend.services.supabase_sync import sync_all_from_sqlite  # noqa: E402


if __name__ == "__main__":
    conn = get_connection()
    init_db(conn)
    results = sync_all_from_sqlite(conn)
    conn.close()
    print("Supabase sync results:", results)
    if not results["startups"] or not results["founders"]:
        print(
            "Note: Run data/supabase_schema.sql in your Supabase SQL Editor first "
            "(and set SUPABASE_SERVICE_ROLE_KEY in .env if RLS is enabled)."
        )
        sys.exit(1)
