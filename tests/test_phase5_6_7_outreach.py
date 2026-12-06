"""Tests for Phases 5, 6, 7: email validator, drafting, and outreach tracking."""

from pathlib import Path
from fastapi.testclient import TestClient

from backend.app import app
from backend.services.verify import validate_email_draft
from data.seed import seed_database


def test_email_validator_rejects_hallucinated_entities() -> None:
    user = {"education": ["IIT Bombay"], "companies": ["Flipkart"]}
    founder = {
        "name": "Hemant Phalak",
        "college": "IIT Bombay",
        "past_companies": ["Samsung Research", "Flipkart"],
        "startup_name": "Entvin",
    }

    good_body = (
        "Hi Hemant, Both of us studied at IIT Bombay and worked at Flipkart. "
        "I am excited about Entvin and would love a quick 15-minute chat next week."
    )
    res_good = validate_email_draft(good_body, user, founder)
    assert res_good.valid is True
    assert res_good.violations == []

    bad_body = (
        "Hi Hemant, I saw you worked at Google and studied at Stanford. "
        "I would love to chat about Entvin."
    )
    res_bad = validate_email_draft(bad_body, user, founder)
    assert res_bad.valid is False
    assert any("google" in v.lower() for v in res_bad.violations)
    assert any("stanford" in v.lower() for v in res_bad.violations)


def test_full_api_flow_end_to_end(tmp_path: Path, monkeypatch) -> None:
    db_file = tmp_path / "e2e.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_file))
    seed_database(db_path=db_file)

    client = TestClient(app)
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["startups"] >= 50

    # Save profile
    prof = client.post(
        "/api/profile",
        json={
            "education": ["IIT Bombay"],
            "companies": ["Flipkart"],
            "skills": ["Python", "NLP", "LLMs"],
            "interests": ["AI/DevTools"],
            "raw_cv_text": "IIT Bombay, Flipkart, Python, NLP, LLMs",
        },
    )
    assert prof.status_code == 200

    # Rank
    ranked = client.post("/api/matches/rank")
    assert ranked.status_code == 200
    matches = ranked.json()
    assert len(matches) == 10
    top_founder_id = matches[0]["founder_id"]

    # Draft email (use_llm=False for deterministic fast test)
    draft = client.post(
        "/api/outreach/draft",
        json={"founder_id": top_founder_id, "use_llm": False},
    )
    assert draft.status_code == 200
    draft_data = draft.json()
    assert draft_data["valid"] is True
    outreach_id = draft_data["id"]

    # Dry-run send
    sent = client.post(f"/api/outreach/{outreach_id}/send", json={"dry_run": True})
    assert sent.status_code == 200
    assert sent.json()["status"] == "sent"

    # Update status to replied + notes
    patched = client.patch(
        f"/api/outreach/{outreach_id}",
        json={"status": "replied", "notes": "Founder replied, call Tuesday"},
    )
    assert patched.status_code == 200
    assert patched.json()["status"] == "replied"
    assert "call Tuesday" in patched.json()["notes"]
