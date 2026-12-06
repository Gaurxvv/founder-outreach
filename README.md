<img src="assets/icon.svg" width="64" height="64" alt="">

# Proof — Indian Startup Founder Outreach & Matching

An end-to-end, free and open-source tool to discover Indian Seed–Series B startups, verify founder emails from public sources, parse a candidate CV, rank founder matches with transparent reasons, draft fact-checked outreach emails, and track replies.

## Architecture

- **Backend (`/backend`):** FastAPI + SQLite (`backend/db.py`, `backend/app.py`)
  - `services/parse.py`: PDF text extraction via `pdfplumber` + structured JSON extraction via local Ollama (`qwen2.5:3b` / `llama3.2`) with a deterministic heuristic fallback.
  - `services/rank.py`: Transparent scoring (shared college +30, shared past company +25, skill/sector overlap +25, `all-MiniLM-L6-v2` semantic similarity +20).
  - `services/email.py` & `services/verify.py`: Grounded template + optional Ollama polish, plus a strict fact-checking validator that rejects any unverified company/college mention.
- **Data (`/data`):** `startups.csv` (115 startups), `founders.csv` (126 founders), and `seed.py` loader.
- **Scripts (`/scripts`):** `email_finder.py` and `verify_emails.py` (BeautifulSoup + sitemap + GitHub + OpenPGP/Gravatar + syntax, DNS MX, catch-all, and SMTP `RCPT TO` checks) generating `email_report.md`.
- **Frontend (`/frontend`):** Next.js 15 + TypeScript + Tailwind CSS 5-screen web UI (Onboarding, Ranked Matches with Confirmed-only & Sector filters, Founder Profile, Email Editor with confidence warnings, Outreach Tracker).

## Setup & Run Locally

1. **Create virtual environment and install dependencies:**
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   # macOS/Linux:
   source .venv/bin/activate

   pip install -r requirements.txt
   ```

2. **Configure environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your Gmail App Password and USER_SELF_EMAIL (never commit .env)
   ```

3. **Seed the SQLite database (Phase 1):**
   ```bash
   python data/seed.py
   ```

4. **Run the email finder & verifier on all founders (Phase 2):**
   ```bash
   python scripts/email_finder.py --limit 150
   ```

5. **Start the Backend (FastAPI on port 8000):**
   ```bash
   uvicorn backend.app:app --reload --port 8000
   ```

6. **Start the Frontend (Next.js on port 3000):**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   Open [http://localhost:3000](http://localhost:3000) (Next.js proxies `/api/*` to `http://127.0.0.1:8000`).

6. **Run tests:**
   ```bash
   pytest -v
   ```

## Environment Variables (`.env`)

| Variable | Purpose | Default |
| --- | --- | --- |
| `DATABASE_PATH` | SQLite DB path | `data/proof.db` |
| `OLLAMA_BASE_URL` | Local Ollama endpoint (optional) | `http://localhost:11434` |
| `OLLAMA_MODEL` | Local model for CV parsing & email polish | `qwen2.5:3b` |
| `SMTP_HOST` | Gmail SMTP server | `smtp.gmail.com` |
| `SMTP_PORT` | SMTP TLS port | `587` |
| `SMTP_USER` | Your Gmail address | — |
| `SMTP_PASSWORD` | Your Gmail App Password | — |
| `USER_SELF_EMAIL` | **Only** address emails can be sent to | — |

## Safety & Limitations

- **No real founders are ever emailed:** `send_email_to_self()` hard-codes `To: USER_SELF_EMAIL`.
- **No LinkedIn scraping:** Only public company pages and public startup directories are queried.
- **Port 25 / SMTP verification:** Many residential/cloud networks block outbound port 25; when blocked or when a domain is catch-all, MX-valid pattern candidates are labeled `likely` rather than `confirmed`.
- **Ollama optionality:** If Ollama is not running locally, CV parsing falls back to deterministic keyword/section extraction and email drafting uses the grounded template.
