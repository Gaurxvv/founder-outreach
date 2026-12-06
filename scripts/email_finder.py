"""Email finder & verifier CLI: discovers public emails, infers patterns, verifies, and writes email_report.md."""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

import httpx

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.db import get_connection  # noqa: E402
from scripts.verify_emails import verify_email  # noqa: E402

PUBLIC_PATHS = ("", "/about", "/contact", "/team")
GENERIC_PREFIXES = {
    "info",
    "contact",
    "support",
    "hello",
    "sales",
    "careers",
    "jobs",
    "privacy",
    "security",
    "press",
    "legal",
    "noreply",
    "no-reply",
    "admin",
    "team",
    "help",
}


def extract_domain_emails(html: str, domain: str) -> list[str]:
    """Extract unique email addresses belonging to `domain` from HTML text."""
    pattern = re.compile(
        rf"[A-Za-z0-9._%+-]+@{re.escape(domain)}",
        re.IGNORECASE,
    )
    found = {m.group(0).lower() for m in pattern.finditer(html)}
    return sorted(found)


def fetch_public_emails(domain: str, source_url: str | None = None, timeout: float = 5.0) -> list[str]:
    """Fetch public company pages (never LinkedIn) and extract emails for `domain`."""
    urls = [f"https://{domain}{path}" for path in PUBLIC_PATHS]
    if source_url and "linkedin.com" not in source_url.lower():
        urls.append(source_url)

    found: set[str] = set()
    headers = {"User-Agent": "ProofOutreachResearchBot/1.0 (+public-pages-only)"}
    with httpx.Client(timeout=timeout, follow_redirects=True, headers=headers) as client:
        for url in urls:
            try:
                resp = client.get(url)
                if resp.status_code == 200 and resp.text:
                    found.update(extract_domain_emails(resp.text, domain))
            except Exception:
                continue
    return sorted(found)


def infer_pattern(name: str, confirmed_email: str) -> str | None:
    """Infer pattern name from a confirmed founder name + email."""
    parts = [re.sub(r"[^a-z]", "", p.lower()) for p in name.split() if p.strip()]
    if not parts:
        return None
    first = parts[0]
    last = parts[-1] if len(parts) > 1 else ""
    local = confirmed_email.split("@", 1)[0].lower()

    if local == first:
        return "first"
    if last and local == f"{first}.{last}":
        return "first.last"
    if last and local == f"{first}{last}":
        return "firstlast"
    if last and local == f"{first[0]}{last}":
        return "flast"
    if last and local == f"{first[0]}.{last}":
        return "f.last"
    return None


def generate_candidates(name: str, domain: str, preferred_pattern: str | None = None) -> list[str]:
    """Generate ordered email candidates for a founder name and company domain."""
    parts = [re.sub(r"[^a-z]", "", p.lower()) for p in name.split() if p.strip()]
    if not parts:
        return []
    first = parts[0]
    last = parts[-1] if len(parts) > 1 else ""

    mapping: dict[str, str] = {"first": f"{first}@{domain}"}
    if last:
        mapping["first.last"] = f"{first}.{last}@{domain}"
        mapping["firstlast"] = f"{first}{last}@{domain}"
        mapping["flast"] = f"{first[0]}{last}@{domain}"
        mapping["f.last"] = f"{first[0]}.{last}@{domain}"

    order = ["first", "first.last", "flast", "f.last", "firstlast"]
    if preferred_pattern and preferred_pattern in mapping:
        order = [preferred_pattern] + [p for p in order if p != preferred_pattern]

    return [mapping[p] for p in order if p in mapping]


def run_email_finder(limit: int = 25, report_path: Path | None = None, skip_smtp: bool = False) -> Path:
    """Run email discovery & verification on up to `limit` founders and write email_report.md."""
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT f.id, f.name, f.startup_id, f.email AS existing_email, f.source_url,
               s.name AS startup_name, s.domain
        FROM founders f
        JOIN startups s ON s.id = f.startup_id
        ORDER BY f.id
        LIMIT ?
        """,
        (limit,),
    ).fetchall()

    domain_patterns: dict[str, str] = {}
    results_rows: list[dict[str, str]] = []
    status_counts: Counter[str] = Counter()

    for row in rows:
        domain = row["domain"].strip().lower()
        name = row["name"].strip()

        public_emails = fetch_public_emails(domain, source_url=row["source_url"])
        personal_public = [
            e for e in public_emails if e.split("@", 1)[0] not in GENERIC_PREFIXES
        ]

        first_token = re.sub(r"[^a-z]", "", name.split()[0].lower()) if name.split() else ""
        matched_public = next(
            (e for e in personal_public if first_token and first_token in e.split("@", 1)[0]),
            None,
        )

        if matched_public:
            pattern = infer_pattern(name, matched_public)
            if pattern:
                domain_patterns[domain] = pattern
            vr = verify_email(matched_public, found_on_public_page=True, skip_smtp=skip_smtp)
            email_source = "public_website"
        else:
            preferred = domain_patterns.get(domain)
            candidates = generate_candidates(name, domain, preferred_pattern=preferred)
            chosen = candidates[0] if candidates else (row["existing_email"] or "")
            vr = verify_email(
                chosen,
                found_on_public_page=False,
                inferred_from_confirmed_pattern=preferred is not None,
                skip_smtp=skip_smtp,
            )
            email_source = (
                f"inferred_pattern:{preferred}" if preferred else "candidate_pattern_check"
            )

        conn.execute(
            """
            UPDATE founders
            SET email = ?, email_status = ?, email_source = ?
            WHERE id = ?
            """,
            (vr.email, vr.status, email_source, row["id"]),
        )
        status_counts[vr.status] += 1
        results_rows.append(
            {
                "founder": name,
                "startup": row["startup_name"],
                "domain": domain,
                "email": vr.email,
                "status": vr.status,
                "mx": vr.mx_host or "none",
                "reason": vr.reason,
            }
        )

    conn.commit()
    conn.close()

    out_path = report_path or (ROOT_DIR / "email_report.md")
    lines = [
        "# Email Finder & Verification Report",
        "",
        f"- **Founders evaluated:** {len(results_rows)}",
        f"- **Confirmed:** {status_counts['confirmed']}",
        f"- **Likely:** {status_counts['likely']}",
        f"- **Unverified:** {status_counts['unverified']}",
        "",
        "## Method Summary",
        "1. Extracted startup domain from `startups.domain` and queried public company pages (`/`, `/about`, `/contact`, `/team`, and `source_url`, excluding LinkedIn).",
        "2. Inferred domain email pattern when a matching personal address was found on public pages.",
        "3. Generated ordered candidates (`first@`, `first.last@`, `flast@`, `f.last@`, `firstlast@`).",
        "4. Validated syntax, resolved DNS MX records, probed for catch-all behavior, and checked SMTP `RCPT TO` (when port 25 is reachable).",
        "",
        "## Results",
        "",
        "| Founder | Startup | Domain | Email | Status | MX Host | Reason |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in results_rows:
        lines.append(
            f"| {r['founder']} | {r['startup']} | {r['domain']} | {r['email']} | "
            f"{r['status']} | {r['mx']} | {r['reason']} |"
        )

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Find and verify founder emails.")
    parser.add_argument("--limit", type=int, default=25, help="Number of founders to process (20-30).")
    parser.add_argument("--skip-smtp", action="store_true", help="Skip live SMTP port-25 probes.")
    args = parser.parse_args()
    report = run_email_finder(limit=args.limit, skip_smtp=args.skip_smtp)
    print(f"Wrote report to {report}")
