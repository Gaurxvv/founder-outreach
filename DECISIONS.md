# Architecture & Design Decisions

This document records key technical choices made during development and why.

## General
- **Repo layout:** `/backend` (FastAPI + SQLite + services), `/data` (CSVs + seed script), `/frontend` (static HTML/CSS/JS served directly by FastAPI), `/scripts` (CLI tools for email finding/verification).
- **Database:** SQLite (`sqlite3` stdlib) with explicit schema initialization in `backend/db.py`. Minimal dependencies, deterministic, and easy to inspect.
- **No API keys in repo:** All credentials (Gmail SMTP app password, optional Ollama URL) live in `.env`, excluded via `.gitignore`.

## Phase 1: Data & Selection Rule
- **Selection Rule:** "Seed to Series B, India-first tech startups (founded 2018-2026) with strong technical or domain-expert founders in AI/DevTools, Fintech, SaaS, Climate/EV, and Consumer/Healthtech, sourced from public company pages and startup directories."
- **Data Integrity:** 115 startups and 126 founders in `startups.csv` and `founders.csv`, every row with a verifiable `source_url` (company websites or Y Combinator directory). No LinkedIn scraping.

## Phase 2: Email Finder & Verifier
- Queries public company pages (`/`, `/about`, `/contact`, `/team`, and `source_url`, never LinkedIn) via `httpx`.
- Infers domain email pattern (`first`, `first.last`, `flast`, `f.last`, `firstlast`) from any discovered personal address.
- Runs syntax check, DNS MX lookup (`dnspython`), catch-all probe, and SMTP `RCPT TO`. When outbound port 25 is blocked or a domain is catch-all, MX-valid candidates are labeled `likely` rather than `confirmed`.

## Phase 3: Profile Ingestion
- Extracts PDF text using `pdfplumber`.
- Uses local Ollama (`qwen2.5:3b` / `llama3.2`) with `format: "json"` for structured extraction (`education`, `companies`, `skills`, `interests`), falling back to a deterministic regex/keyword parser if Ollama is unavailable, and always presenting an editable form to the user.

## Phase 4: Matching & Ranking
- Transparent 100-point scoring formula:
  - Shared college: +30
  - Shared past company: +25
  - Skill & sector overlap: up to +25 (up to 15 for skills, 10 for sector)
  - Semantic similarity via `all-MiniLM-L6-v2` (`sentence-transformers`): up to +20 (with token cosine fallback if model weights cannot be loaded offline).
- Stores human-readable reasons as JSON in `matches.reasons`.

## Phase 5: Email Drafting & Fact Validator
- Generates a ~100-word draft from a grounded template using stored facts, optionally polished by local Ollama.
- `validate_email_draft()` scans the draft against a corpus of known companies and colleges and rejects any entity not present in the user's or founder's stored facts. If LLM polish fails validation, it automatically falls back to the deterministic template.

## Phases 6 & 7: UI & Outreach Tracking
- **Next.js 15 + TypeScript + Tailwind CSS** in `/frontend`, proxying `/api/*` to FastAPI (`http://127.0.0.1:8000`) via `next.config.ts` rewrites.
- 5 views: Onboarding (PDF upload + editable form), Ranked Matches (with Confirmed-emails-only & sector filters), Founder Profile, Email Editor (with catch-all/unverified warnings and fact validator), and Outreach Tracker (4-column Kanban: `drafted`, `sent`, `replied`, `followup`).
- `send_email_to_self()` hard-enforces sending only to `USER_SELF_EMAIL` via Gmail SMTP.

## Phase 8: Deployment
- Added `Dockerfile` and `render.yaml` for one-command deployment to Render or Hugging Face Spaces (Docker SDK), seeding SQLite during build/startup.
