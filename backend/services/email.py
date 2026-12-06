"""Phase 5: Grounded email drafting + Gmail SMTP self-send helper."""

from __future__ import annotations

import json
import os
import smtplib
from email.message import EmailMessage
from typing import Any

import httpx

from backend.services.verify import DraftValidationResult, validate_email_draft


def _extract_candidate_name(raw_cv_text: str) -> str:
    """Extract candidate name from the top lines of raw_cv_text, falling back to 'Candidate'."""
    for line in raw_cv_text.splitlines():
        clean = line.strip()
        if not clean or len(clean) > 40:
            continue
        lower = clean.lower()
        if any(tok in lower for tok in ("@", "http", "www.", "resume", "curriculum", "education", "experience", "skills")):
            continue
        if any(ch.isdigit() for ch in clean):
            continue
        words = [w for w in clean.split() if w.isalpha()]
        if 1 <= len(words) <= 4:
            return " ".join(words)
    return "Candidate"


def _format_hook(reason: str, startup_name: str, sector: str) -> str:
    """Turn a machine-readable match reason into a natural opening sentence."""
    r = reason.strip().rstrip(".")
    if r.startswith("Both studied at "):
        college = r.replace("Both studied at ", "", 1)
        return f"As a fellow {college} alum, I've been closely following what you're building at {startup_name}."
    if r.startswith("Both worked at "):
        comp = r.replace("Both worked at ", "", 1)
        return f"Having both worked at {comp}, I've been following {startup_name}'s progress closely."
    if r.startswith("Shared skills: "):
        skills_str = r.replace("Shared skills: ", "", 1)
        return f"With overlapping experience in {skills_str}, I've been following {startup_name}'s work closely."
    if r.startswith("Sector alignment in "):
        sec = r.replace("Sector alignment in ", "", 1)
        return f"I've been spending a lot of time in {sec} and following {startup_name}'s work closely."
    return f"I've been following {startup_name}'s work in {sector} closely."


def _format_why_work_here(why_work: str) -> str:
    """Ensure why_work_here reads as a natural sentence."""
    text = why_work.strip().rstrip(".")
    if not text:
        return ""
    lower_first = text[0].lower() + text[1:] if len(text) > 1 else text.lower()
    if lower_first.startswith(("work ", "build ", "help ", "scale ", "join ")):
        return f"I'm especially drawn to the chance to {lower_first}."
    return f"What stands out most is {lower_first}."


def build_template_draft(
    user_profile: dict[str, Any],
    founder: dict[str, Any],
    reasons: list[str],
) -> tuple[str, str]:
    """Build a concise (~80-100 word) cold outreach email strictly from stored facts."""
    founder_first = str(founder["name"]).split()[0]
    startup_name = str(founder["startup_name"])
    sector = str(founder.get("sector", "tech"))
    why_work = str(founder.get("why_work_here", "")).strip()

    hook = _format_hook(reasons[0] if reasons else "", startup_name, sector)
    why_sentence = _format_why_work_here(why_work)

    user_skills = [str(s).strip() for s in user_profile.get("skills", []) if str(s).strip()]
    skill_phrase = (
        f"I bring hands-on experience in {', '.join(user_skills[:3])}"
        if user_skills
        else "I'm a builder looking to join an early-stage team"
    )

    subject = f"Quick note from a fellow builder — {startup_name}"
    middle = f"{hook} {why_sentence}".strip()
    candidate_name = _extract_candidate_name(str(user_profile.get("raw_cv_text", "")))
    body = (
        f"Hi {founder_first},\n\n"
        f"{middle}\n\n"
        f"{skill_phrase}, and I'd love to learn where your team could use extra hands right now. "
        f"Would you be open to a quick 15-minute chat next week?\n\n"
        f"Best,\n"
        f"{candidate_name}"
    )
    return subject, body


def draft_email_for_match(
    user_profile: dict[str, Any],
    founder: dict[str, Any],
    reasons: list[str],
    all_known_entities: set[str] | None = None,
    use_llm: bool = True,
) -> dict[str, Any]:
    """Draft an email from stored facts, optionally polish via Ollama, and validate."""
    subject, template_body = build_template_draft(user_profile, founder, reasons)
    body = template_body
    generator = "template"

    if use_llm:
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
        model = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
        allowed_facts = {
            "founder_name": founder.get("name"),
            "founder_college": founder.get("college"),
            "founder_past_companies": founder.get("past_companies"),
            "startup_name": founder.get("startup_name"),
            "startup_sector": founder.get("sector"),
            "why_work_here": founder.get("why_work_here"),
            "user_education": user_profile.get("education", []),
            "user_companies": user_profile.get("companies", []),
            "user_skills": user_profile.get("skills", []),
            "shared_reasons": reasons,
        }
        prompt = (
            "Rewrite this cold outreach email to sound natural and concise (~90-110 words), "
            "keeping ONE specific hook and ONE clear ask. "
            "STRICT RULE: Only use facts in ALLOWED_FACTS. Never mention any other company, "
            "college, or metric.\n\n"
            f"ALLOWED_FACTS: {json.dumps(allowed_facts)}\n\n"
            f"DRAFT:\n{template_body}\n\n"
            "Return ONLY the email body text."
        )
        try:
            with httpx.Client(timeout=12.0) as client:
                resp = client.post(
                    f"{base_url}/api/generate",
                    json={"model": model, "prompt": prompt, "stream": False},
                )
                resp.raise_for_status()
                polished = resp.json().get("response", "").strip()
                if polished:
                    check = validate_email_draft(
                        polished, user_profile, founder, all_known_entities=all_known_entities
                    )
                    if check.valid:
                        body = polished
                        generator = f"ollama:{model}"
        except Exception:
            pass

    validation: DraftValidationResult = validate_email_draft(
        body, user_profile, founder, all_known_entities=all_known_entities
    )
    if not validation.valid:
        # Fallback to deterministic template if polished output failed validation
        body = template_body
        generator = "template_fallback"
        validation = validate_email_draft(
            body, user_profile, founder, all_known_entities=all_known_entities
        )

    return {
        "subject": subject,
        "body": body,
        "valid": validation.valid,
        "violations": validation.violations,
        "word_count": validation.word_count,
        "generator": generator,
    }


def send_email_to_self(subject: str, body: str, intended_founder_email: str = "") -> dict[str, Any]:
    """Send outreach email ONLY to the user's own configured USER_SELF_EMAIL via Gmail SMTP."""
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER", "").strip()
    smtp_password = os.getenv("SMTP_PASSWORD", "").strip()
    self_email = os.getenv("USER_SELF_EMAIL", "").strip() or smtp_user

    if not self_email or not smtp_user or not smtp_password:
        raise RuntimeError(
            "SMTP_USER, SMTP_PASSWORD, and USER_SELF_EMAIL must be configured in .env to send."
        )

    msg = EmailMessage()
    msg["From"] = smtp_user
    msg["To"] = self_email  # Hard-enforced: never email any founder directly
    msg["Subject"] = f"[TEST TO SELF | Intended: {intended_founder_email}] {subject}"
    msg.set_content(
        f"Safety Notice: Delivered only to your own address ({self_email}).\n"
        f"Intended Founder Email: {intended_founder_email}\n"
        f"{'-' * 50}\n\n"
        f"{body}"
    )

    with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
        server.starttls()
        server.login(smtp_user, smtp_password)
        server.send_message(msg)

    return {"delivered_to": self_email, "intended_founder_email": intended_founder_email}
