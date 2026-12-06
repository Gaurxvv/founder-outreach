"""Tests for Phase 2: email pattern inference, candidate generation, and verification."""

from scripts.email_finder import extract_domain_emails, generate_candidates, infer_pattern
from scripts.verify_emails import check_syntax, verify_email


def test_extract_domain_emails() -> None:
    html = """
    <a href="mailto:vivek@sarvam.ai">Email</a>
    <span>press@otherdomain.com</span>
    <p>Contact pratyush@sarvam.ai for research.</p>
    """
    found = extract_domain_emails(html, "sarvam.ai")
    assert found == ["pratyush@sarvam.ai", "vivek@sarvam.ai"]


def test_infer_pattern_and_generate_candidates() -> None:
    assert infer_pattern("Vivek Raghavan", "vivek@sarvam.ai") == "first"
    assert infer_pattern("Vivek Raghavan", "vivek.raghavan@sarvam.ai") == "first.last"
    assert infer_pattern("Vivek Raghavan", "vraghavan@sarvam.ai") == "flast"

    cands = generate_candidates("Pratyush Kumar", "sarvam.ai", preferred_pattern="first.last")
    assert cands[0] == "pratyush.kumar@sarvam.ai"
    assert "pratyush@sarvam.ai" in cands


def test_verify_email_syntax_and_no_mx() -> None:
    assert check_syntax("founder@sarvam.ai") is True
    assert check_syntax("not-an-email") is False

    bad = verify_email("bad-email")
    assert bad.status == "unverified"
    assert bad.syntax_valid is False

    no_mx = verify_email("test@nonexistent-domain-xyz-12345.invalid")
    assert no_mx.status == "unverified"
    assert no_mx.has_mx is False
