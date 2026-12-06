"""Phase 3: PDF CV text extraction via pdfplumber and structured profile parsing via Ollama (with deterministic fallback)."""

from __future__ import annotations

import io
import json
import os
import re
from typing import Any

import httpx
import pdfplumber
from pydantic import BaseModel, Field


class ParsedProfile(BaseModel):
    education: list[str] = Field(default_factory=list)
    companies: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    interests: list[str] = Field(default_factory=list)
    raw_cv_text: str = ""
    parser_used: str = "heuristic"


KNOWN_COLLEGES = [
    "IIT Bombay",
    "IIT Delhi",
    "IIT Madras",
    "IIT Kanpur",
    "IIT Kharagpur",
    "IIT Roorkee",
    "IIT Guwahati",
    "IIT BHU",
    "BITS Pilani",
    "IIIT Hyderabad",
    "IIIT Allahabad",
    "NIT Surathkal",
    "NIT Trichy",
    "NIT Warangal",
    "NIT Calicut",
    "IIM Ahmedabad",
    "IIM Bangalore",
    "IIM Calcutta",
    "Delhi University",
    "University of Pennsylvania",
    "UC Berkeley",
    "Stanford",
    "MIT",
]

KNOWN_SKILLS = [
    "Python",
    "TypeScript",
    "JavaScript",
    "Go",
    "Rust",
    "Java",
    "C++",
    "React",
    "Next.js",
    "FastAPI",
    "Node.js",
    "SQL",
    "PostgreSQL",
    "Kubernetes",
    "Docker",
    "AWS",
    "GCP",
    "LLMs",
    "NLP",
    "Machine Learning",
    "Deep Learning",
    "PyTorch",
    "Distributed Systems",
    "Product Management",
    "Product Strategy",
    "FinTech",
    "SaaS",
    "Data Engineering",
    "Open Source",
    "Computer Vision",
]

KNOWN_INTERESTS = [
    "AI/DevTools",
    "AI",
    "DevTools",
    "Fintech",
    "SaaS",
    "Climate/EV",
    "Climate",
    "EV",
    "Healthtech",
    "Consumer",
    "Open Source",
    "Developer Tools",
    "LLMs",
]


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Extract text from PDF bytes using pdfplumber."""
    text_parts: list[str] = []
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            extracted = page.extract_text() or ""
            if extracted.strip():
                text_parts.append(extracted.strip())
    return "\n\n".join(text_parts)


def heuristic_parse_cv(raw_text: str) -> ParsedProfile:
    """Deterministic fallback parser when Ollama is unavailable or returns invalid JSON."""
    text_lower = raw_text.lower()

    education = [c for c in KNOWN_COLLEGES if c.lower() in text_lower]
    skills = [s for s in KNOWN_SKILLS if re.search(rf"\b{re.escape(s.lower())}\b", text_lower)]
    interests = [i for i in KNOWN_INTERESTS if re.search(rf"\b{re.escape(i.lower())}\b", text_lower)]

    companies: list[str] = []
    # Look for "Experience" / "Worked at" / "Companies" lines or common patterns
    for line in raw_text.splitlines():
        clean = line.strip()
        m = re.search(r"(?:at|@|company[:\s]+)\s*([A-Z][A-Za-z0-9&.\- ]{1,30})", clean)
        if m:
            candidate = m.group(1).strip(" ,.-|")
            if candidate and candidate not in education and candidate not in companies:
                companies.append(candidate)

    # Also check explicit comma-separated "Companies:" line if present
    comp_line = re.search(r"(?i)^companies?\s*:\s*(.+)$", raw_text, re.MULTILINE)
    if comp_line:
        for item in comp_line.group(1).split(","):
            item_clean = item.strip()
            if item_clean and item_clean not in companies:
                companies.append(item_clean)

    edu_line = re.search(r"(?i)^education\s*:\s*(.+)$", raw_text, re.MULTILINE)
    if edu_line:
        for item in edu_line.group(1).split(","):
            item_clean = item.strip()
            if item_clean and item_clean not in education:
                education.append(item_clean)

    return ParsedProfile(
        education=education[:10],
        companies=companies[:10],
        skills=skills[:20],
        interests=interests[:10],
        raw_cv_text=raw_text,
        parser_used="heuristic",
    )


def parse_cv_with_ollama(raw_text: str, timeout: float = 15.0) -> ParsedProfile:
    """Call local Ollama (Qwen2.5 / Llama 3.2) for strict JSON extraction, with heuristic fallback."""
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    model = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")

    prompt = (
        "Extract structured resume fields from the CV text below. "
        "Return ONLY valid JSON with exact keys: "
        '{"education": [string], "companies": [string], "skills": [string], "interests": [string]}. '
        "Do not invent facts not present in the CV.\n\n"
        f"CV TEXT:\n{raw_text[:6000]}"
    )

    try:
        with httpx.Client(timeout=timeout) as client:
            resp = client.post(
                f"{base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "format": "json",
                    "stream": False,
                },
            )
            resp.raise_for_status()
            payload: dict[str, Any] = resp.json()
            raw_json = payload.get("response", "{}")
            data = json.loads(raw_json)
            return ParsedProfile(
                education=[str(x).strip() for x in data.get("education", []) if str(x).strip()],
                companies=[str(x).strip() for x in data.get("companies", []) if str(x).strip()],
                skills=[str(x).strip() for x in data.get("skills", []) if str(x).strip()],
                interests=[str(x).strip() for x in data.get("interests", []) if str(x).strip()],
                raw_cv_text=raw_text,
                parser_used=f"ollama:{model}",
            )
    except Exception:
        return heuristic_parse_cv(raw_text)
