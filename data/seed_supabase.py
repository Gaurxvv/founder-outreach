"""Seed startups.csv and founders.csv into Supabase via PostgREST."""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path

import httpx
from dotenv import load_dotenv

load_dotenv()

DATA_DIR = Path(__file__).resolve().parent


def seed_supabase() -> None:
    url = (os.getenv("NEXT_PUBLIC_SUPABASE_URL") or "").rstrip("/")
    key = (
        os.getenv("SUPABASE_SERVICE_ROLE_KEY")
        or os.getenv("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY")
        or ""
    ).strip()

    if not url or not key:
        raise RuntimeError(
            "Set NEXT_PUBLIC_SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY (or publishable key) in .env"
        )

    headers = {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Prefer": "resolution=merge-duplicates",
    }

    with (DATA_DIR / "startups.csv").open("r", encoding="utf-8-sig", newline="") as f:
        startups = [
            {
                "id": int(r["id"]),
                "name": r["name"].strip(),
                "domain": r["domain"].strip(),
                "sector": r["sector"].strip(),
                "stage": r["stage"].strip(),
                "city": r["city"].strip(),
                "description": r["description"].strip(),
                "why_work_here": r["why_work_here"].strip(),
                "source_url": r["source_url"].strip(),
            }
            for r in csv.DictReader(f)
        ]

    with (DATA_DIR / "founders.csv").open("r", encoding="utf-8-sig", newline="") as f:
        founders = [
            {
                "id": int(r["id"]),
                "startup_id": int(r["startup_id"]),
                "name": r["name"].strip(),
                "role": r["role"].strip(),
                "college": r["college"].strip(),
                "past_companies": json.loads(r.get("past_companies", "[]") or "[]"),
                "skills": r.get("skills", "").strip(),
                "bio": r.get("bio", "").strip(),
                "source_url": r["source_url"].strip(),
                "email": r.get("email", "").strip(),
                "email_status": (r.get("email_status") or "unverified").strip().lower(),
                "email_source": r.get("email_source", "").strip(),
            }
            for r in csv.DictReader(f)
        ]

    with httpx.Client(timeout=30.0) as client:
        r1 = client.post(f"{url}/rest/v1/startups", headers=headers, json=startups)
        r1.raise_for_status()
        r2 = client.post(f"{url}/rest/v1/founders", headers=headers, json=founders)
        r2.raise_for_status()

    print(f"Seeded {len(startups)} startups and {len(founders)} founders into Supabase.")


if __name__ == "__main__":
    seed_supabase()
