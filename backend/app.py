"""FastAPI application for Indian Startup Founder Outreach & Matching."""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.db import db_session, init_db
from backend.services.email import draft_email_for_match, send_email_to_self
from backend.services.parse import extract_text_from_pdf, parse_cv_with_ollama
from backend.services.rank import rank_founders_for_user
from backend.services.supabase_sync import (
    sync_matches_to_supabase,
    sync_outreach_row_to_supabase,
    sync_profile_to_supabase,
)
from backend.services.verify import validate_email_draft

ROOT_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(title="Indian Startup Founder Outreach & Matching", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_db()


# --- Pydantic Schemas ---


class ProfilePayload(BaseModel):
    education: list[str] = Field(default_factory=list)
    companies: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    interests: list[str] = Field(default_factory=list)
    raw_cv_text: str = ""


class DraftRequest(BaseModel):
    founder_id: int
    user_id: int = 1
    use_llm: bool = True


class ValidateRequest(BaseModel):
    founder_id: int
    user_id: int = 1
    body: str


class OutreachUpdate(BaseModel):
    subject: str | None = None
    body: str | None = None
    status: Literal["drafted", "sent", "replied", "followup"] | None = None
    notes: str | None = None


class SendRequest(BaseModel):
    dry_run: bool = False


# --- Helper functions ---


def _row_to_profile(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "education": json.loads(row["education"]),
        "companies": json.loads(row["companies"]),
        "skills": json.loads(row["skills"]),
        "interests": json.loads(row["interests"]),
        "raw_cv_text": row["raw_cv_text"],
    }


def _get_all_known_entities(conn: sqlite3.Connection) -> set[str]:
    entities: set[str] = set()
    for r in conn.execute("SELECT name FROM startups").fetchall():
        entities.add(r["name"].lower())
    for r in conn.execute("SELECT college, past_companies FROM founders").fetchall():
        if r["college"]:
            entities.add(r["college"].lower())
        for c in json.loads(r["past_companies"] or "[]"):
            entities.add(str(c).lower())
    return entities


def _get_founder_with_startup(conn: sqlite3.Connection, founder_id: int) -> dict[str, Any]:
    row = conn.execute(
        """
        SELECT f.*, s.name AS startup_name, s.domain, s.sector, s.stage, s.city,
               s.description, s.why_work_here, s.source_url AS startup_source_url
        FROM founders f
        JOIN startups s ON s.id = f.startup_id
        WHERE f.id = ?
        """,
        (founder_id,),
    ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Founder not found")
    d = dict(row)
    d["past_companies"] = json.loads(d["past_companies"] or "[]")
    return d


# --- API Endpoints ---


@app.get("/api/health")
def health(conn: sqlite3.Connection = Depends(db_session)) -> dict[str, Any]:
    startups = conn.execute("SELECT COUNT(*) FROM startups").fetchone()[0]
    founders = conn.execute("SELECT COUNT(*) FROM founders").fetchone()[0]
    return {
        "status": "ok",
        "startups": startups,
        "founders": founders,
        "self_email": os.getenv("USER_SELF_EMAIL", "").strip(),
    }


@app.get("/api/startups")
def list_startups(conn: sqlite3.Connection = Depends(db_session)) -> list[dict[str, Any]]:
    rows = conn.execute("SELECT * FROM startups ORDER BY id").fetchall()
    return [dict(r) for r in rows]


@app.get("/api/founders")
def list_founders(conn: sqlite3.Connection = Depends(db_session)) -> list[dict[str, Any]]:
    rows = conn.execute(
        """
        SELECT f.*, s.name AS startup_name, s.domain, s.sector, s.stage, s.city
        FROM founders f
        JOIN startups s ON s.id = f.startup_id
        ORDER BY f.id
        """
    ).fetchall()
    out: list[dict[str, Any]] = []
    for r in rows:
        d = dict(r)
        d["past_companies"] = json.loads(d["past_companies"] or "[]")
        out.append(d)
    return out


@app.get("/api/founders/{founder_id}")
def get_founder(founder_id: int, conn: sqlite3.Connection = Depends(db_session)) -> dict[str, Any]:
    return _get_founder_with_startup(conn, founder_id)


@app.post("/api/profile/upload-pdf")
async def upload_cv_pdf(file: UploadFile = File(...)) -> dict[str, Any]:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file.")
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded PDF is empty.")
    raw_text = extract_text_from_pdf(content)
    if not raw_text.strip():
        raise HTTPException(status_code=422, detail="Could not extract text from PDF.")
    parsed = parse_cv_with_ollama(raw_text)
    return parsed.model_dump()


@app.get("/api/profile")
def get_profile(conn: sqlite3.Connection = Depends(db_session)) -> dict[str, Any] | None:
    row = conn.execute("SELECT * FROM user_profile ORDER BY id DESC LIMIT 1").fetchone()
    if not row:
        return None
    return _row_to_profile(row)


@app.post("/api/profile")
def save_profile(
    payload: ProfilePayload,
    conn: sqlite3.Connection = Depends(db_session),
) -> dict[str, Any]:
    existing = conn.execute("SELECT id FROM user_profile WHERE id = 1").fetchone()
    if existing:
        conn.execute(
            """
            UPDATE user_profile
            SET education = ?, companies = ?, skills = ?, interests = ?, raw_cv_text = ?
            WHERE id = 1
            """,
            (
                json.dumps(payload.education),
                json.dumps(payload.companies),
                json.dumps(payload.skills),
                json.dumps(payload.interests),
                payload.raw_cv_text,
            ),
        )
    else:
        conn.execute(
            """
            INSERT INTO user_profile (id, education, companies, skills, interests, raw_cv_text)
            VALUES (1, ?, ?, ?, ?, ?)
            """,
            (
                json.dumps(payload.education),
                json.dumps(payload.companies),
                json.dumps(payload.skills),
                json.dumps(payload.interests),
                payload.raw_cv_text,
            ),
        )
    conn.commit()
    row = conn.execute("SELECT * FROM user_profile WHERE id = 1").fetchone()
    assert row is not None
    profile_dict = _row_to_profile(row)
    sync_profile_to_supabase(profile_dict)
    return profile_dict


@app.post("/api/matches/rank")
def compute_matches(
    user_id: int = 1,
    top_k: int = 10,
    conn: sqlite3.Connection = Depends(db_session),
) -> list[dict[str, Any]]:
    try:
        ranked = rank_founders_for_user(conn, user_id=user_id, top_k=top_k)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    for item in ranked:
        if isinstance(item["founder"].get("past_companies"), str):
            item["founder"]["past_companies"] = json.loads(
                item["founder"]["past_companies"] or "[]"
            )
    sync_matches_to_supabase(ranked)
    return ranked


@app.get("/api/matches")
def get_matches(
    user_id: int = 1,
    limit: int = 10,
    conn: sqlite3.Connection = Depends(db_session),
) -> list[dict[str, Any]]:
    rows = conn.execute(
        """
        SELECT m.user_id, m.founder_id, m.score, m.reasons,
               f.*, s.name AS startup_name, s.domain, s.sector, s.stage, s.city,
               s.description, s.why_work_here, s.source_url AS startup_source_url
        FROM matches m
        JOIN founders f ON f.id = m.founder_id
        JOIN startups s ON s.id = f.startup_id
        WHERE m.user_id = ?
        ORDER BY m.score DESC
        LIMIT ?
        """,
        (user_id, limit),
    ).fetchall()
    out: list[dict[str, Any]] = []
    for r in rows:
        d = dict(r)
        reasons = json.loads(d.pop("reasons") or "[]")
        score = d.pop("score")
        uid = d.pop("user_id")
        fid = d.pop("founder_id")
        d["past_companies"] = json.loads(d["past_companies"] or "[]")
        out.append(
            {
                "user_id": uid,
                "founder_id": fid,
                "score": score,
                "reasons": reasons,
                "founder": d,
            }
        )
    return out


@app.post("/api/outreach/draft")
def create_outreach_draft(
    req: DraftRequest,
    conn: sqlite3.Connection = Depends(db_session),
) -> dict[str, Any]:
    u_row = conn.execute("SELECT * FROM user_profile WHERE id = ?", (req.user_id,)).fetchone()
    if not u_row:
        raise HTTPException(status_code=404, detail="User profile not found. Save profile first.")
    user_profile = _row_to_profile(u_row)
    founder = _get_founder_with_startup(conn, req.founder_id)

    m_row = conn.execute(
        "SELECT reasons FROM matches WHERE user_id = ? AND founder_id = ?",
        (req.user_id, req.founder_id),
    ).fetchone()
    reasons = json.loads(m_row["reasons"]) if m_row else []

    all_entities = _get_all_known_entities(conn)
    result = draft_email_for_match(
        user_profile=user_profile,
        founder=founder,
        reasons=reasons,
        all_known_entities=all_entities,
        use_llm=req.use_llm,
    )

    cur = conn.execute(
        """
        INSERT INTO outreach (founder_id, subject, body, status, notes)
        VALUES (?, ?, ?, 'drafted', ?)
        """,
        (
            req.founder_id,
            result["subject"],
            result["body"],
            f"Generated via {result['generator']}",
        ),
    )
    conn.commit()
    outreach_id = cur.lastrowid
    assert outreach_id is not None
    sync_outreach_row_to_supabase(conn, outreach_id)
    return {
        "id": outreach_id,
        "founder_id": req.founder_id,
        "status": "drafted",
        **result,
    }


@app.post("/api/outreach/validate")
def validate_outreach_body(
    req: ValidateRequest,
    conn: sqlite3.Connection = Depends(db_session),
) -> dict[str, Any]:
    u_row = conn.execute("SELECT * FROM user_profile WHERE id = ?", (req.user_id,)).fetchone()
    if not u_row:
        raise HTTPException(status_code=404, detail="User profile not found")
    user_profile = _row_to_profile(u_row)
    founder = _get_founder_with_startup(conn, req.founder_id)
    all_entities = _get_all_known_entities(conn)
    res = validate_email_draft(
        req.body, user_profile, founder, all_known_entities=all_entities
    )
    return {
        "valid": res.valid,
        "violations": res.violations,
        "word_count": res.word_count,
    }


@app.get("/api/outreach")
def list_outreach(conn: sqlite3.Connection = Depends(db_session)) -> list[dict[str, Any]]:
    rows = conn.execute(
        """
        SELECT o.*, f.name AS founder_name, f.role AS founder_role, f.email AS founder_email,
               f.email_status, s.name AS startup_name, s.domain
        FROM outreach o
        JOIN founders f ON f.id = o.founder_id
        JOIN startups s ON s.id = f.startup_id
        ORDER BY o.id DESC
        """
    ).fetchall()
    return [dict(r) for r in rows]


@app.patch("/api/outreach/{outreach_id}")
def update_outreach(
    outreach_id: int,
    payload: OutreachUpdate,
    conn: sqlite3.Connection = Depends(db_session),
) -> dict[str, Any]:
    existing = conn.execute("SELECT * FROM outreach WHERE id = ?", (outreach_id,)).fetchone()
    if not existing:
        raise HTTPException(status_code=404, detail="Outreach item not found")

    subject = payload.subject if payload.subject is not None else existing["subject"]
    body = payload.body if payload.body is not None else existing["body"]
    status = payload.status if payload.status is not None else existing["status"]
    notes = payload.notes if payload.notes is not None else existing["notes"]

    conn.execute(
        """
        UPDATE outreach
        SET subject = ?, body = ?, status = ?, notes = ?
        WHERE id = ?
        """,
        (subject, body, status, notes, outreach_id),
    )
    conn.commit()
    sync_outreach_row_to_supabase(conn, outreach_id)
    updated = conn.execute("SELECT * FROM outreach WHERE id = ?", (outreach_id,)).fetchone()
    return dict(updated)


@app.post("/api/outreach/{outreach_id}/send")
def send_outreach(
    outreach_id: int,
    req: SendRequest | None = None,
    conn: sqlite3.Connection = Depends(db_session),
) -> dict[str, Any]:
    row = conn.execute(
        """
        SELECT o.*, f.email AS founder_email, f.startup_id
        FROM outreach o
        JOIN founders f ON f.id = o.founder_id
        WHERE o.id = ?
        """,
        (outreach_id,),
    ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Outreach item not found")

    u_row = conn.execute("SELECT * FROM user_profile ORDER BY id DESC LIMIT 1").fetchone()
    if u_row:
        user_profile = _row_to_profile(u_row)
        founder = _get_founder_with_startup(conn, row["founder_id"])
        all_entities = _get_all_known_entities(conn)
        check = validate_email_draft(
            row["body"], user_profile, founder, all_known_entities=all_entities
        )
        if not check.valid:
            raise HTTPException(
                status_code=422,
                detail={"message": "Draft failed fact-check", "violations": check.violations},
            )

    dry_run = req.dry_run if req else False
    if dry_run:
        delivery_info = {
            "delivered_to": "dry_run_self",
            "intended_founder_email": row["founder_email"] or "",
        }
    else:
        try:
            delivery_info = send_email_to_self(
                subject=row["subject"],
                body=row["body"],
                intended_founder_email=row["founder_email"] or "",
            )
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    sent_at = datetime.now(timezone.utc).isoformat()
    conn.execute(
        "UPDATE outreach SET status = 'sent', sent_at = ? WHERE id = ?",
        (sent_at, outreach_id),
    )
    conn.commit()
    sync_outreach_row_to_supabase(conn, outreach_id)
    return {"id": outreach_id, "status": "sent", "sent_at": sent_at, **delivery_info}

