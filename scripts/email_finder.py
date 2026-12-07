"""Open-source email finder & verifier CLI:
1. Crawls public company pages + sitemap.xml + internal links via BeautifulSoup (mailto:, text, obfuscated [at]).
2. Queries GitHub public API for @domain emails when available (no LinkedIn scraping).
3. Infers domain email patterns and generates ordered candidates.
4. Verifies syntax, DNS MX, catch-all, and SMTP RCPT TO, then writes email_report.md.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.db import get_connection  # noqa: E402
from scripts.verify_emails import VerificationResult, verify_email  # noqa: E402

PUBLIC_PATHS = ("", "/about", "/about-us", "/contact", "/team", "/people", "/founders", "/press")
CRAWL_KEYWORDS = ("about", "team", "people", "leadership", "founder", "contact", "press", "legal")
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
    "hi",
    "hey",
    "office",
    "hr",
    "media",
}


def extract_domain_emails(html: str, domain: str) -> list[str]:
    """Extract unique email addresses belonging to `domain` from HTML, mailto links, and obfuscated text."""
    found: set[str] = set()
    escaped_domain = re.escape(domain)

    # 1. Direct regex on raw HTML
    direct_pat = re.compile(rf"[A-Za-z0-9._%+-]+@{escaped_domain}", re.IGNORECASE)
    found.update(m.group(0).lower() for m in direct_pat.finditer(html))

    # 2. Obfuscated patterns like "name [at] domain" or "name (at) domain"
    obf_pat = re.compile(
        rf"([A-Za-z0-9._%+-]+)\s*(?:\[at\]|\(at\)|@)\s*{escaped_domain}",
        re.IGNORECASE,
    )
    for m in obf_pat.finditer(html):
        found.add(f"{m.group(1).lower()}@{domain.lower()}")

    # 3. BeautifulSoup mailto: links
    try:
        soup = BeautifulSoup(html, "html.parser")
        for a in soup.find_all("a", href=True):
            href = str(a["href"]).strip()
            if href.lower().startswith("mailto:"):
                addr = href[7:].split("?", 1)[0].strip().lower()
                if addr.endswith(f"@{domain.lower()}"):
                    found.add(addr)
    except Exception:
        pass

    return sorted(found)


def _discover_sitemap_urls(client: httpx.Client, domain: str, max_urls: int = 8) -> list[str]:
    """Parse sitemap.xml for relevant team/about/contact URLs on `domain`."""
    urls: list[str] = []
    try:
        resp = client.get(f"https://{domain}/sitemap.xml")
        if resp.status_code == 200 and "<loc>" in resp.text:
            locs = re.findall(r"<loc>\s*(https?://[^<\s]+)\s*</loc>", resp.text, re.IGNORECASE)
            for loc in locs:
                if any(kw in loc.lower() for kw in CRAWL_KEYWORDS):
                    urls.append(loc)
                    if len(urls) >= max_urls:
                        break
    except Exception:
        pass
    return urls


def _discover_internal_links(html: str, base_url: str, domain: str, max_links: int = 6) -> list[str]:
    """Use BeautifulSoup to find relevant internal links on the same domain."""
    links: list[str] = []
    seen: set[str] = set()
    try:
        soup = BeautifulSoup(html, "html.parser")
        for a in soup.find_all("a", href=True):
            href = str(a["href"]).strip()
            full = urljoin(base_url, href)
            parsed = urlparse(full)
            if domain.lower() not in parsed.netloc.lower():
                continue
            path_lower = parsed.path.lower()
            if any(kw in path_lower for kw in CRAWL_KEYWORDS) and full not in seen:
                seen.add(full)
                links.append(full)
                if len(links) >= max_links:
                    break
    except Exception:
        pass
    return links


def fetch_github_domain_emails(client: httpx.Client, domain: str, startup_name: str = "") -> list[str]:
    """Search public GitHub user profiles and org repo commits for public @domain emails."""
    found: set[str] = set()
    headers = {"Accept": "application/vnd.github+json"}
    domain_lower = domain.lower()

    # 1. GitHub user search by email domain
    try:
        resp = client.get(
            "https://api.github.com/search/users",
            params={"q": f"{domain} in:email", "per_page": 5},
            headers=headers,
        )
        if resp.status_code == 200:
            for item in resp.json().get("items", [])[:5]:
                user_url = item.get("url")
                if not user_url:
                    continue
                u_resp = client.get(user_url, headers=headers)
                if u_resp.status_code == 200:
                    email = (u_resp.json().get("email") or "").strip().lower()
                    if email.endswith(f"@{domain_lower}"):
                        found.add(email)
    except Exception:
        pass

    # 2. GitHub org public repo commit author emails
    slugs = list(
        dict.fromkeys(
            s
            for s in [
                domain_lower.split(".")[0],
                re.sub(r"[^a-z0-9-]", "", startup_name.lower().replace(" ", "-")),
                re.sub(r"[^a-z0-9]", "", startup_name.lower()),
            ]
            if s
        )
    )
    for slug in slugs[:2]:
        try:
            r_resp = client.get(
                f"https://api.github.com/orgs/{slug}/repos",
                params={"per_page": 3, "sort": "pushed"},
                headers=headers,
            )
            if r_resp.status_code != 200:
                continue
            for repo in r_resp.json()[:2]:
                full_name = repo.get("full_name")
                if not full_name:
                    continue
                c_resp = client.get(
                    f"https://api.github.com/repos/{full_name}/commits",
                    params={"per_page": 10},
                    headers=headers,
                )
                if c_resp.status_code == 200:
                    for c in c_resp.json():
                        author = (c.get("commit") or {}).get("author") or {}
                        email = (author.get("email") or "").strip().lower()
                        if email.endswith(f"@{domain_lower}") and "noreply" not in email:
                            found.add(email)
            # Also check org public events for commit author emails
            ev_resp = client.get(
                f"https://api.github.com/orgs/{slug}/events/public",
                params={"per_page": 20},
                headers=headers,
            )
            if ev_resp.status_code == 200:
                for ev in ev_resp.json():
                    for c in (ev.get("payload") or {}).get("commits") or []:
                        email = ((c.get("author") or {}).get("email") or "").strip().lower()
                        if email.endswith(f"@{domain_lower}") and "noreply" not in email:
                            found.add(email)
            if found:
                break
        except Exception:
            continue

    return sorted(found)


def check_public_corroboration(email: str, timeout: float = 3.0) -> str | None:
    """Check OpenPGP keyserver and Gravatar (404 if absent) for exact email corroboration."""
    clean = email.strip().lower()
    if not clean or "@" not in clean:
        return None
    sha256_hash = hashlib.sha256(clean.encode("utf-8")).hexdigest()
    md5_hash = hashlib.md5(clean.encode("utf-8")).hexdigest()

    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        try:
            pgp = client.get(f"https://keys.openpgp.org/vks/v1/by-email/{clean}")
            if pgp.status_code == 200 and "BEGIN PGP PUBLIC KEY" in pgp.text:
                return "openpgp_keyserver"
        except Exception:
            pass

        for h in (sha256_hash, md5_hash):
            try:
                grav = client.get(f"https://www.gravatar.com/avatar/{h}?d=404")
                if grav.status_code == 200:
                    return "gravatar_profile"
            except Exception:
                pass
    return None


def fetch_public_emails(
    domain: str,
    source_url: str | None = None,
    startup_name: str = "",
    timeout: float = 3.5,
    use_github: bool = True,
) -> list[str]:
    """Fetch public company pages, sitemap.xml, internal links, and GitHub (never LinkedIn)."""
    seed_urls = [f"https://{domain}{path}" for path in PUBLIC_PATHS]
    if source_url and "linkedin.com" not in source_url.lower():
        seed_urls.append(source_url)

    found: set[str] = set()
    visited: set[str] = set()
    headers = {"User-Agent": "ProofOutreachResearchBot/1.0 (+public-pages-only)"}

    with httpx.Client(timeout=timeout, follow_redirects=True, headers=headers) as client:
        extra_urls = _discover_sitemap_urls(client, domain)
        queue = list(dict.fromkeys(seed_urls + extra_urls))

        idx = 0
        while idx < len(queue) and len(visited) < 14:
            url = queue[idx]
            idx += 1
            if url in visited or "linkedin.com" in url.lower():
                continue
            visited.add(url)
            try:
                resp = client.get(url)
                if resp.status_code == 200 and resp.text:
                    found.update(extract_domain_emails(resp.text, domain))
                    if idx == 1:  # Expand internal links from homepage
                        for internal in _discover_internal_links(resp.text, str(resp.url), domain):
                            if internal not in visited and internal not in queue:
                                queue.append(internal)
            except Exception:
                continue

        if use_github:
            found.update(fetch_github_domain_emails(client, domain, startup_name=startup_name))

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


def run_email_finder(limit: int = 150, report_path: Path | None = None, skip_smtp: bool = False) -> Path:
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

    # Crawl each unique domain once concurrently for speed
    unique_domains: dict[str, tuple[str | None, str]] = {}
    for row in rows:
        d = row["domain"].strip().lower()
        if d not in unique_domains:
            unique_domains[d] = (row["source_url"], row["startup_name"])

    domain_public_emails: dict[str, list[str]] = {}
    pool = concurrent.futures.ThreadPoolExecutor(max_workers=16)
    try:
        future_map = {
            pool.submit(fetch_public_emails, d, src, sname): d
            for d, (src, sname) in unique_domains.items()
        }
        done_domains = 0
        try:
            for fut in concurrent.futures.as_completed(future_map, timeout=60):
                d = future_map[fut]
                done_domains += 1
                if done_domains % 30 == 0 or done_domains == len(unique_domains):
                    print(f"Crawled {done_domains}/{len(unique_domains)} domains...", flush=True)
                try:
                    domain_public_emails[d] = fut.result(timeout=1)
                except Exception:
                    domain_public_emails[d] = []
        except concurrent.futures.TimeoutError:
            print(f"Crawl timeout reached at {done_domains}/{len(unique_domains)} domains; continuing...", flush=True)
    finally:
        pool.shutdown(wait=False, cancel_futures=True)

    domain_patterns: dict[str, str] = {}

    def _process_founder(row_dict: dict) -> tuple[int, str, VerificationResult, str, dict[str, str]]:
        domain = row_dict["domain"].strip().lower()
        name = row_dict["name"].strip()
        public_emails = domain_public_emails.get(domain, [])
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
            if not candidates and row_dict["existing_email"]:
                candidates = [row_dict["existing_email"]]

            vr: VerificationResult | None = None
            email_source = (
                f"inferred_pattern:{preferred}" if preferred else "candidate_pattern_check"
            )
            for cand in candidates:
                attempt = verify_email(
                    cand,
                    found_on_public_page=False,
                    inferred_from_confirmed_pattern=preferred is not None,
                    skip_smtp=skip_smtp,
                )
                vr = attempt
                if attempt.status == "confirmed":
                    inferred = infer_pattern(name, attempt.email)
                    if inferred:
                        domain_patterns[domain] = inferred
                    email_source = "smtp_candidate_confirmed"
                    break
                # Stop probing further candidates if domain has no MX or is catch-all/unreachable
                if not attempt.has_mx or attempt.is_catch_all or attempt.smtp_accepted is None:
                    break

            assert vr is not None
            if vr.status == "likely" and vr.has_mx:
                corr = check_public_corroboration(vr.email)
                if corr:
                    vr = VerificationResult(
                        email=vr.email,
                        syntax_valid=vr.syntax_valid,
                        has_mx=vr.has_mx,
                        mx_host=vr.mx_host,
                        is_catch_all=vr.is_catch_all,
                        smtp_accepted=vr.smtp_accepted,
                        status="confirmed",
                        reason=f"corroborated_{corr}",
                    )
                    email_source = corr

        summary = {
            "founder": name,
            "startup": row_dict["startup_name"],
            "domain": domain,
            "email": vr.email,
            "status": vr.status,
            "mx": vr.mx_host or "none",
            "reason": vr.reason,
        }
        return row_dict["id"], email_source, vr, domain, summary

    row_dicts = [dict(r) for r in rows]
    processed: list[tuple[int, str, VerificationResult, str, dict[str, str]]] = []
    v_pool = concurrent.futures.ThreadPoolExecutor(max_workers=16)
    try:
        v_futures = {v_pool.submit(_process_founder, rd): rd for rd in row_dicts}
        done_f = 0
        try:
            for fut in concurrent.futures.as_completed(v_futures, timeout=120):
                done_f += 1
                if done_f % 30 == 0 or done_f == len(row_dicts):
                    print(f"Verified {done_f}/{len(row_dicts)} founders...", flush=True)
                try:
                    processed.append(fut.result(timeout=1))
                except Exception:
                    pass
        except concurrent.futures.TimeoutError:
            print(f"Verification timeout reached at {done_f}/{len(row_dicts)} founders.", flush=True)
    finally:
        v_pool.shutdown(wait=False, cancel_futures=True)

    results_rows: list[dict[str, str]] = []
    status_counts: Counter[str] = Counter()
    for fid, email_source, vr, _domain, summary in processed:
        conn.execute(
            """
            UPDATE founders
            SET email = ?, email_status = ?, email_source = ?
            WHERE id = ?
            """,
            (vr.email, vr.status, email_source, fid),
        )
        status_counts[vr.status] += 1
        results_rows.append(summary)

    conn.commit()
    conn.close()

    results_rows.sort(
        key=lambda r: {"confirmed": 0, "likely": 1, "unverified": 2}.get(r["status"], 3)
    )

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
        "1. Crawled public company pages (`/`, `/about`, `/about-us`, `/contact`, `/team`, `/people`, `/founders`, `/press`), `sitemap.xml`, internal links via BeautifulSoup (`mailto:` + obfuscated `[at]`), and public GitHub user email search (excluding LinkedIn).",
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
    parser.add_argument("--limit", type=int, default=150, help="Number of founders to process.")
    parser.add_argument("--skip-smtp", action="store_true", help="Skip live SMTP port-25 probes.")
    args = parser.parse_args()
    report = run_email_finder(limit=args.limit, skip_smtp=args.skip_smtp)
    print(f"Wrote report to {report}")
