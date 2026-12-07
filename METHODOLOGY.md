# Proof — Cold-Emailing Tool for Indian Startup Founders (Methodology)

---

## 1. Approach

**The problem:** Job-seeking engineers and operators want to reach early-stage startup founders directly rather than disappearing into ATS job portals. However, manual research across dozens of startups takes hours, generic templates get ignored, and naive LLM-generated cold emails frequently hallucinate fake shared experiences (e.g., claiming a shared alma mater or past employer that never existed).

**What I built:** An end-to-end, local-first, 100% open-source cold-emailing and founder-matching workspace built with FastAPI, SQLite (+ optional Supabase sync), and Next.js 15:
1. **Candidate Onboarding:** Upload a PDF resume (`pdfplumber` + local Ollama or deterministic heuristic fallback) or fill/edit a structured profile (`education`, `companies`, `skills`, `interests`).
2. **Transparent Matching & Ranking:** Scores 180 founders across 140 Indian startups using an interpretable 100-point formula combining exact shared facts and `all-MiniLM-L6-v2` semantic similarity, attaching human-readable reason chips to every match.
3. **Founder Dossier:** Shows founder bio, college, past companies, skills, email verification status, startup `why_work_here`, and public `source_url` links.
4. **Grounded Email Drafting & Fact-Checker:** Generates a concise (~80–100 word) outreach email from stored facts, validates it with a strict entity-level fact-checker (`validate_email_draft`), and lets the user edit, dry-run, or open in their mail client (`mailto:`) with a confirmation prompt if the email is unconfirmed.
5. **Outreach Tracker:** A 4-column Kanban board (`drafted`, `sent`, `replied`, `followup`) with inline notes.

**How I went from a minimal brief to a product:** I built incrementally in 8 phases—starting with a verified SQLite schema and CSV seed, then building and testing the email finder/verifier on real domains, CV PDF parsing, ranking, fact-checked drafting, and finally upgrading the UI from static HTML to a Next.js 15 + TypeScript + Tailwind v4 editorial light-mode interface. Every architectural choice and trade-off was logged in `DECISIONS.md` and verified with `pytest` (`9 passed`).

---

## 2. Data sourcing

**Selection rule:** *"Seed to Series B, India-first tech startups (founded 2018–2026) with strong technical or domain-expert founders in AI/DevTools, Fintech, SaaS, Climate/EV, and Consumer/Healthtech, sourced from public company pages and startup directories."*

**How I chose startups I would want to work at:**
- Focused on Seed to Series B companies where founders still read direct outreach and hire early builders.
- Prioritized product- and engineering-heavy sectors in India (AI/DevTools like Sarvam AI, Composio, Portkey, TrueFoundry, Hasura, Appsmith, SigNoz; Fintech like Setu, Decentro, RazorpayX, Fi Money; Climate/EV like Ather Energy, Exponent Energy, Log9; SaaS and Consumer/Healthtech).
- Recorded a specific `why_work_here` hook for each startup so outreach emails reflect why a builder would genuinely want to join.

**Permitted public sources & provenance:**
- Collected **140 startups** (`data/startups.csv`) and **180 founders** (`data/founders.csv`) from official company websites and public directories such as Y Combinator's public company directory.
- **No LinkedIn scraping:** LinkedIn URLs are never used or queried.
- Enforced `source_url` validation in `data/seed.py` so every startup and founder row must carry a verifiable public URL before loading into SQLite.

---

## 3. Email-finding method

Implemented in `scripts/email_finder.py` and `scripts/verify_emails.py` using free, open-source Python tools (`httpx`, `beautifulsoup4`, `dnspython`, `smtplib`):

1. **Public Page & Open-Source Discovery (no LinkedIn):**
   - Crawls `/`, `/about`, `/about-us`, `/contact`, `/team`, `/people`, `/founders`, `/press`, `sitemap.xml`, and internal links via BeautifulSoup (`mailto:` links and obfuscated `[at]` / `(at)` patterns).
   - Queries GitHub's public API (`/search/users` and org `/repos` + `/events/public` commit author emails) for `@domain` addresses, which is especially effective for AI/DevTools founders.
   - Filters out generic role prefixes (`info@`, `support@`, `careers@`, etc.).
2. **Pattern Inference & Candidate Generation:**
   - If a matching personal email is found publicly, infers the domain format (`first`, `first.last`, `flast`, `f.last`, `firstlast`) and propagates it to co-founders. Otherwise generates ordered candidates.
3. **4-Stage Verification (`verify_email`) + Corroboration:**
   - **Syntax check:** Regex format validation.
   - **DNS MX lookup:** Resolves the highest-priority MX host via `dnspython` (no MX → `unverified`).
   - **Catch-all probe:** Sends `SMTP RCPT TO` for a random nonexistent address (`nonexistent-<hex>@domain`) to detect catch-all servers.
   - **Multi-candidate SMTP `RCPT TO` probe:** Probes candidates on port 25 without sending an email:
     - Public page + valid MX, or `250`/`251` on a non-catch-all server → **`confirmed`**
     - `5xx` rejection across candidates, or no MX → **`unverified`**
     - Catch-all domain or port 25 unreachable/greylisted (with valid MX) → **`likely`**
   - **OpenPGP & Gravatar corroboration:** For `likely` candidates, checks `keys.openpgp.org` and Gravatar (`?d=404`); a match upgrades the address to **`confirmed`**.

**Observed results across all 180 founders (`email_report.md`):**
- **Confirmed:** `87`
- **Likely:** `59`
- **Unverified:** `34`

**Cost per 1,000 founders:**
- **$0 in API/enrichment fees** (replaces paid APIs like Hunter/Apollo/ZeroBounce with open-source crawling, DNS, and SMTP).
- **Compute/network cost:** ~10–15 minutes of local/VPS execution with 16 concurrent workers (~2 minutes observed for 180 founders with domain caching and bounded timeouts).

---

## 4. Matching and personalisation

**Transparent 100-point ranking (`backend/services/rank.py`):**
- **Shared college (`+30`):** Exact/normalized match between user education and founder `college` (e.g., *"Both studied at IIT Bombay."*).
- **Shared past company (`+25`):** Overlap between user companies and founder `past_companies` (e.g., *"Both worked at Flipkart."*).
- **Skill & sector overlap (up to `+25`):** `+5` per overlapping skill (capped at `15`) plus `+10` for target sector alignment.
- **Semantic similarity (up to `+20`):** Cosine similarity using `sentence-transformers` (`all-MiniLM-L6-v2`) between the user's CV/profile text and the founder + startup description (with a token-cosine fallback if offline).
- Every match stores its score and human-readable `reasons` JSON in SQLite, rendered as reason chips in the UI.

**Keeping every email true and personal (`backend/services/email.py` & `verify.py`):**
- **Fact-grounded template + optional local LLM polish:** Converts machine-readable match reasons into natural opening hooks (e.g., *"As a fellow IIT Bombay alum..."* or *"With overlapping experience in Python, TypeScript..."*), pairs them with the startup's `why_work_here`, extracts the candidate's name from the top of `raw_cv_text`, and ends with one clear 15-minute chat ask (~80–100 words).
- **Hard fact-check validator (`validate_email_draft`):** Scans every draft against known companies and colleges and **rejects** any entity not present in the user's or founder's stored facts. If an LLM-polished draft fails validation, the system automatically falls back to the deterministic template.
- **UI guardrails:** Displays an inline confirmation prompt before opening `mailto:` if a founder's email is `likely` or `unverified`.

---

## 5. Tools and AI used

- **AI Coding Assistant:** Used agentic coding assistance (Antigravity / Gemini) to scaffold, iterate, debug, and test the full-stack application across 8 structured phases.
- **Embedding Model:** `sentence-transformers/all-MiniLM-L6-v2` (open-source, runs locally on CPU) for semantic profile-to-founder matching.
- **Local LLM (Optional):** Ollama (`qwen2.5:3b` / `llama3.2`) for structured CV JSON extraction and email polishing, paired with a zero-dependency deterministic heuristic fallback so the tool works even without Ollama installed.
- **Free & Open-Source Libraries:** `FastAPI`, `uvicorn`, `pdfplumber`, `httpx`, `beautifulsoup4`, `dnspython`, `pytest`, `Next.js 15`, `React 19`, `Tailwind CSS v4`, `@phosphor-icons/react`, `SQLite`, and `Supabase` (free tier).

---

## 6. Tech stack and architecture

- **Frontend (`/frontend`):** Next.js 15 (App Router, TypeScript, Tailwind CSS v4, Geist + Geist Mono fonts, Phosphor Icons). Proxies `/api/*` to the FastAPI backend via `next.config.ts` rewrites.
- **Backend (`/backend`):** FastAPI REST API (`app.py`) with modular services (`services/parse.py`, `services/rank.py`, `services/email.py`, `services/verify.py`, `services/supabase_sync.py`).
- **Database (`/data`):** SQLite (`data/proof.db`) as the primary fast local store (`startups`, `founders`, `user_profile`, `matches`, `outreach`) with indexes on `founders(startup_id)`, `founders(email_status)`, and `outreach(founder_id)`, plus automatic non-blocking sync to **Supabase (Postgres)** via PostgREST (`supabase_schema.sql`, `seed_supabase.py`).
- **Scripts & Tests (`/scripts`, `/tests`):** Standalone CLI email finder/verifier (`email_finder.py`, `verify_emails.py`) and 9 `pytest` unit/integration tests covering seeding, email parsing/verification, PDF extraction, ranking, fact-checking, and end-to-end API flows.

**Why this stack:** FastAPI + SQLite keeps local setup instant (`0` external dependencies), `all-MiniLM-L6-v2` + `pdfplumber` run 100% locally with zero API costs, and Next.js + Tailwind gives a clean, responsive 5-screen product UI.

---

## 7. Costs

- **Current cost to run:** **$0/month.**
  - All Python & Node dependencies are free/open-source.
  - Embeddings (`all-MiniLM-L6-v2`), PDF parsing (`pdfplumber`), and email verification (`httpx` + `dnspython` + `smtplib`) run locally at $0 API cost.
  - Supabase free tier hosts the synced Postgres tables at $0.
  - Gmail SMTP self-testing or `mailto:` handoff costs $0.
- **Estimated cost at scale (e.g., 10,000 founders / 1,000 active users):**
  - **Hosting:** ~$7–$20/month (1 small VPS with outbound port 25 open for SMTP verification + FastAPI backend; Vercel free/Pro for Next.js; Supabase free/Pro at $25/mo for larger Postgres storage).
  - **Embeddings & LLM:** $0 if kept local on CPU/Ollama, or ~$1–$5/month for batch inference if offloaded to a small GPU/serverless endpoint.
  - **Email verification:** Still **$0 per 1,000 founders** in third-party API fees using our open-source pipeline.

---

## 8. Limitations and trade-offs

1. **Catch-all mail servers (`59 / 180` `likely`):** Catch-all domains accept any `RCPT TO`, so SMTP cannot distinguish real inboxes from nonexistent ones without actually sending an email (which is prohibited during the assignment). We mitigated this with GitHub commit, OpenPGP, and Gravatar corroboration plus an explicit UI warning/confirmation step.
2. **Port 25 restrictions:** Many residential ISPs and cloud providers (like Render/Vercel) block outbound port 25. On those networks, SMTP probes time out and MX-valid candidates default to `likely`.
3. **Heuristic CV fallback when Ollama isn't running:** The regex/keyword fallback reliably extracts known colleges, skills, and companies, but a local LLM (`qwen2.5:3b`) handles unconventional resume formatting better.
4. **No automated OAuth Gmail send:** Used `mailto:` redirect + optional `.env` Gmail SMTP self-send to keep the app key-free and compliant with the rule against emailing real founders.

---

## 9. Beyond the product (brownie points)

If taking this from an assignment to a scalable product:
1. **Continuous Data & Signal Pipeline:** Schedule a weekly worker that ingests new YC/accelerator batches, Product Hunt launches, and Indian funding announcements, enriching founders with recent podcast/blog/GitHub activity so outreach hooks reference *what they shipped this week*, not just static bios.
2. **Gmail / Outlook OAuth + Reply Detection:** Replace manual status updates in the Kanban tracker with OAuth read-only thread sync that automatically moves cards from `sent` → `replied` and schedules polite 5-day follow-up reminders.
3. **Warm-Path & Community Graph:** In a community like Proofr, surface warm intros (*"2 Proofr members previously worked at Razorpay"*) alongside cold outreach.
4. **Deliverability & Feedback Loop:** Track real bounce rates per domain pattern to continuously calibrate confidence scores and retire stale patterns automatically.
