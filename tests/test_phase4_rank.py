"""Tests for Phase 4: transparent founder scoring and ranking."""

import json
from pathlib import Path

from backend.db import get_connection
from backend.services.rank import rank_founders_for_user, score_founder
from data.seed import seed_database


def test_score_founder_reasons() -> None:
    user = {
        "education": ["IIT Bombay"],
        "companies": ["Flipkart"],
        "skills": ["LLMs", "NLP"],
        "interests": ["AI/DevTools"],
    }
    founder = {
        "name": "Hemant Phalak",
        "college": "IIT Bombay",
        "past_companies": ["Samsung Research", "Flipkart"],
        "skills": "Machine Learning, NLP, Backend Systems",
        "sector": "AI/DevTools",
        "startup_name": "Entvin",
        "city": "Bengaluru",
    }
    score, reasons = score_founder(user, founder, semantic_sim=0.5)
    assert score >= 60.0
    assert any("IIT Bombay" in r for r in reasons)
    assert any("Flipkart" in r for r in reasons)
    assert any("NLP" in r for r in reasons)


def test_rank_founders_persists_top_10(tmp_path: Path) -> None:
    db_file = tmp_path / "rank_test.db"
    seed_database(db_path=db_file)
    conn = get_connection(db_file)
    try:
        conn.execute(
            """
            INSERT INTO user_profile (id, education, companies, skills, interests, raw_cv_text)
            VALUES (1, ?, ?, ?, ?, ?)
            """,
            (
                json.dumps(["IIT Bombay"]),
                json.dumps(["Flipkart"]),
                json.dumps(["Python", "NLP", "LLMs"]),
                json.dumps(["AI/DevTools"]),
                "IIT Bombay grad who worked at Flipkart building NLP and LLM systems.",
            ),
        )
        conn.commit()
        top10 = rank_founders_for_user(conn, user_id=1, top_k=10)
        assert len(top10) == 10
        assert top10[0]["score"] >= top10[-1]["score"]
        assert len(top10[0]["reasons"]) >= 1
    finally:
        conn.close()
