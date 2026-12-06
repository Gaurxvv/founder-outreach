"""Tests for Phase 3: PDF extraction and CV profile parsing."""

import io
from reportlab.pdfgen import canvas

from backend.services.parse import extract_text_from_pdf, heuristic_parse_cv


def _make_sample_pdf_bytes(lines: list[str]) -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    y = 750
    for line in lines:
        c.drawString(72, y, line)
        y -= 20
    c.save()
    return buf.getvalue()


def test_pdf_extraction_and_heuristic_parse() -> None:
    pdf_bytes = _make_sample_pdf_bytes(
        [
            "Aarav Sharma",
            "Education: IIT Bombay, B.Tech Computer Science",
            "Experience: Software Engineer at Flipkart, Intern at Microsoft",
            "Skills: Python, LLMs, Distributed Systems, FastAPI",
            "Interests: AI/DevTools, Fintech",
        ]
    )
    text = extract_text_from_pdf(pdf_bytes)
    assert "IIT Bombay" in text
    assert "Flipkart" in text

    parsed = heuristic_parse_cv(text)
    assert "IIT Bombay" in parsed.education
    assert any("Flipkart" in c for c in parsed.companies)
    assert "Python" in parsed.skills
    assert "LLMs" in parsed.skills
