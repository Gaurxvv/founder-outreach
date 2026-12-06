"""Phase 5: Strict fact-checking validator for drafted outreach emails."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

# Common institutions and companies in our dataset to guard against hallucinated claims.
KNOWN_ENTITY_CORPUS = {
    "iit bombay",
    "iit delhi",
    "iit madras",
    "iit kanpur",
    "iit kharagpur",
    "iit roorkee",
    "iit guwahati",
    "iit bhu",
    "bits pilani",
    "iiit hyderabad",
    "iiit allahabad",
    "nit surathkal",
    "nit warangal",
    "nit calicut",
    "iim ahmedabad",
    "iim bangalore",
    "iim calcutta",
    "iim kozhikode",
    "delhi university",
    "harvard university",
    "stanford",
    "mit",
    "uc berkeley",
    "university of pennsylvania",
    "google",
    "microsoft",
    "amazon",
    "flipkart",
    "razorpay",
    "zomato",
    "swiggy",
    "paytm",
    "goldman sachs",
    "mckinsey",
    "bain",
    "bcg",
    "deloitte",
    "ola",
    "browserstack",
    "freshworks",
    "zoho",
    "oracle",
    "vmware",
    "netskope",
    "cisco",
    "inmobi",
    "uber",
    "meta",
    "apple",
    "stripe",
}


@dataclass
class DraftValidationResult:
    valid: bool
    violations: list[str]
    word_count: int


def collect_allowed_facts(
    user_profile: dict[str, Any],
    founder: dict[str, Any],
    all_known_entities: set[str] | None = None,
) -> tuple[set[str], set[str]]:
    """Return (allowed_entities_lower, corpus_to_check_lower)."""
    allowed: set[str] = set()

    for item in user_profile.get("education", []):
        if str(item).strip():
            allowed.add(str(item).strip().lower())
    for item in user_profile.get("companies", []):
        if str(item).strip():
            allowed.add(str(item).strip().lower())

    if founder.get("college"):
        allowed.add(str(founder["college"]).strip().lower())
    if founder.get("startup_name"):
        allowed.add(str(founder["startup_name"]).strip().lower())

    past = founder.get("past_companies", [])
    if isinstance(past, str):
        try:
            past = json.loads(past)
        except json.JSONDecodeError:
            past = []
    for comp in past:
        if str(comp).strip():
            allowed.add(str(comp).strip().lower())

    corpus = set(KNOWN_ENTITY_CORPUS)
    if all_known_entities:
        corpus.update(e.strip().lower() for e in all_known_entities if e.strip())

    return allowed, corpus


def validate_email_draft(
    body: str,
    user_profile: dict[str, Any],
    founder: dict[str, Any],
    all_known_entities: set[str] | None = None,
    max_words: int = 160,
) -> DraftValidationResult:
    """Reject any draft mentioning a company or college not present in stored facts."""
    allowed, corpus = collect_allowed_facts(user_profile, founder, all_known_entities)
    body_lower = body.lower()
    violations: list[str] = []

    for entity in sorted(corpus):
        if not entity:
            continue
        if re.search(rf"\b{re.escape(entity)}\b", body_lower):
            if not any(entity in a or a in entity for a in allowed):
                violations.append(f"Unverified entity mentioned: '{entity}'")

    word_count = len(re.findall(r"\S+", body))
    if word_count > max_words:
        violations.append(f"Email too long ({word_count} words; max {max_words}).")

    return DraftValidationResult(
        valid=len(violations) == 0,
        violations=violations,
        word_count=word_count,
    )
