"""Email verification utilities: syntax, MX lookup, catch-all detection, and SMTP RCPT check."""

from __future__ import annotations

import re
import secrets
import smtplib
import socket
from dataclasses import dataclass
from typing import Literal

import dns.resolver

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


@dataclass
class VerificationResult:
    email: str
    syntax_valid: bool
    has_mx: bool
    mx_host: str | None
    is_catch_all: bool | None
    smtp_accepted: bool | None
    status: Literal["confirmed", "likely", "unverified"]
    reason: str


def check_syntax(email: str) -> bool:
    """Return True if email matches standard RFC-like syntax."""
    return bool(EMAIL_REGEX.match(email.strip()))


_MX_CACHE: dict[str, str | None] = {}
_CATCH_ALL_CACHE: dict[str, bool | None] = {}


def lookup_mx(domain: str, timeout: float = 3.0) -> str | None:
    """Return highest-priority MX hostname for domain (cached), or None."""
    if domain in _MX_CACHE:
        return _MX_CACHE[domain]
    try:
        resolver = dns.resolver.Resolver()
        resolver.lifetime = timeout
        answers = resolver.resolve(domain, "MX")
        records = sorted(
            ((r.preference, str(r.exchange).rstrip(".")) for r in answers),
            key=lambda x: x[0],
        )
        res = records[0][1] if records else None
    except Exception:
        res = None
    _MX_CACHE[domain] = res
    return res


def _smtp_rcpt_check(mx_host: str, target_email: str, timeout: float = 3.0) -> bool | None:
    """Probe SMTP server with HELO/MAIL FROM/RCPT TO without sending an email.

    Returns True (250/251), False (5xx rejection), or None (blocked/timeout/greylisted).
    """
    try:
        with smtplib.SMTP(mx_host, 25, timeout=timeout) as server:
            server.ehlo_or_helo_if_needed()
            server.mail("verify@example.com")
            code, _ = server.rcpt(target_email)
            if code in (250, 251):
                return True
            if 500 <= code < 600:
                return False
            return None
    except (smtplib.SMTPException, socket.timeout, OSError):
        return None


def verify_email(
    email: str,
    found_on_public_page: bool = False,
    inferred_from_confirmed_pattern: bool = False,
    skip_smtp: bool = False,
) -> VerificationResult:
    """Run syntax, MX, catch-all, and SMTP checks and classify as confirmed/likely/unverified."""
    email = email.strip().lower()
    if not check_syntax(email):
        return VerificationResult(
            email=email,
            syntax_valid=False,
            has_mx=False,
            mx_host=None,
            is_catch_all=None,
            smtp_accepted=None,
            status="unverified",
            reason="invalid_syntax",
        )

    domain = email.split("@", 1)[1]
    mx_host = lookup_mx(domain)
    if not mx_host:
        return VerificationResult(
            email=email,
            syntax_valid=True,
            has_mx=False,
            mx_host=None,
            is_catch_all=None,
            smtp_accepted=None,
            status="unverified",
            reason="no_mx_record",
        )

    if skip_smtp:
        status: Literal["confirmed", "likely", "unverified"] = (
            "confirmed"
            if found_on_public_page
            else ("likely" if inferred_from_confirmed_pattern else "likely")
        )
        return VerificationResult(
            email=email,
            syntax_valid=True,
            has_mx=True,
            mx_host=mx_host,
            is_catch_all=None,
            smtp_accepted=None,
            status=status,
            reason="mx_valid_smtp_skipped",
        )

    if domain in _CATCH_ALL_CACHE:
        catch_all_probe = _CATCH_ALL_CACHE[domain]
    else:
        random_local = f"nonexistent-{secrets.token_hex(6)}"
        catch_all_probe = _smtp_rcpt_check(mx_host, f"{random_local}@{domain}")
        _CATCH_ALL_CACHE[domain] = catch_all_probe
    is_catch_all = catch_all_probe is True

    smtp_accepted = _smtp_rcpt_check(mx_host, email)

    if found_on_public_page:
        return VerificationResult(
            email=email,
            syntax_valid=True,
            has_mx=True,
            mx_host=mx_host,
            is_catch_all=is_catch_all if catch_all_probe is not None else None,
            smtp_accepted=smtp_accepted,
            status="confirmed",
            reason="public_page_and_mx_verified",
        )

    if smtp_accepted is True and not is_catch_all:
        return VerificationResult(
            email=email,
            syntax_valid=True,
            has_mx=True,
            mx_host=mx_host,
            is_catch_all=False,
            smtp_accepted=True,
            status="confirmed",
            reason="smtp_rcpt_accepted_non_catchall",
        )

    if smtp_accepted is False:
        return VerificationResult(
            email=email,
            syntax_valid=True,
            has_mx=True,
            mx_host=mx_host,
            is_catch_all=is_catch_all if catch_all_probe is not None else None,
            smtp_accepted=False,
            status="unverified",
            reason="smtp_rejected_recipient",
        )

    # Port 25 blocked or catch-all domain: MX exists, so pattern/public candidate is likely
    reason = "catch_all_domain" if is_catch_all else "mx_valid_smtp_unreachable"
    if inferred_from_confirmed_pattern:
        reason = f"pattern_inferred_{reason}"
    return VerificationResult(
        email=email,
        syntax_valid=True,
        has_mx=True,
        mx_host=mx_host,
        is_catch_all=is_catch_all if catch_all_probe is not None else None,
        smtp_accepted=smtp_accepted,
        status="likely",
        reason=reason,
    )
