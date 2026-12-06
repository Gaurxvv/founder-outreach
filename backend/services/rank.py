"""Phase 4: Transparent founder matching & ranking with all-MiniLM-L6-v2 embeddings."""

from __future__ import annotations

import json
import math
import re
import sqlite3
from collections import Counter
from typing import Any

_MODEL_CACHE: Any = None
_MODEL_FAILED = False


def _get_embedding_model() -> Any:
    """Lazy-load sentence-transformers all-MiniLM-L6-v2."""
    global _MODEL_CACHE, _MODEL_FAILED
    if _MODEL_FAILED:
        return None
    if _MODEL_CACHE is not None:
        return _MODEL_CACHE
    try:
        from sentence_transformers import SentenceTransformer

        _MODEL_CACHE = SentenceTransformer("all-MiniLM-L6-v2")
        return _MODEL_CACHE
    except Exception:
        _MODEL_FAILED = True
        return None


def _token_cosine_similarity(text_a: str, text_b: str) -> float:
    """Fallback cosine similarity over normalized word frequencies."""
    tokens_a = re.findall(r"[a-z0-9]+", text_a.lower())
    tokens_b = re.findall(r"[a-z0-9]+", text_b.lower())
    if not tokens_a or not tokens_b:
        return 0.0
    ca, cb = Counter(tokens_a), Counter(tokens_b)
    dot = sum(ca[k] * cb[k] for k in set(ca) & set(cb))
    norm_a = math.sqrt(sum(v * v for v in ca.values()))
    norm_b = math.sqrt(sum(v * v for v in cb.values()))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def compute_semantic_similarities(user_text: str, founder_texts: list[str]) -> list[float]:
    """Compute cosine similarities using all-MiniLM-L6-v2 (or token fallback)."""
    if not founder_texts:
        return []
    model = _get_embedding_model()
    if model is not None:
        try:
            embeddings = model.encode([user_text] + founder_texts, normalize_embeddings=True)
            u_vec = embeddings[0]
            sims: list[float] = []
            for f_vec in embeddings[1:]:
                sim = float(sum(float(a) * float(b) for a, b in zip(u_vec, f_vec)))
                sims.append(max(0.0, min(1.0, sim)))
            return sims
        except Exception:
            pass
    return [_token_cosine_similarity(user_text, ft) for ft in founder_texts]


def _normalize(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().lower())


def score_founder(
    user_profile: dict[str, Any],
    founder_row: dict[str, Any],
    semantic_sim: float,
) -> tuple[float, list[str]]:
    """Transparent scoring formula (max 100):
    - Shared college: +30
    - Shared past company: +25
    - Skill & sector overlap: up to +25
    - Semantic embedding similarity (all-MiniLM-L6-v2): up to +20
    """
    reasons: list[str] = []
    score = 0.0

    user_edu = [e.strip() for e in user_profile.get("education", []) if e.strip()]
    user_companies = [c.strip() for c in user_profile.get("companies", []) if c.strip()]
    user_skills = [s.strip() for s in user_profile.get("skills", []) if s.strip()]
    user_interests = [i.strip() for i in user_profile.get("interests", []) if i.strip()]

    f_college = str(founder_row.get("college", "")).strip()
    f_college_norm = _normalize(f_college)
    for edu in user_edu:
        edu_norm = _normalize(edu)
        if edu_norm and f_college_norm and (edu_norm in f_college_norm or f_college_norm in edu_norm):
            score += 30.0
            reasons.append(f"Both studied at {f_college}.")
            break

    f_companies = founder_row.get("past_companies", [])
    if isinstance(f_companies, str):
        try:
            f_companies = json.loads(f_companies)
        except json.JSONDecodeError:
            f_companies = []
    matched_companies: list[str] = []
    for uc in user_companies:
        uc_norm = _normalize(uc)
        for fc in f_companies:
            fc_norm = _normalize(str(fc))
            if uc_norm and fc_norm and (uc_norm == fc_norm or uc_norm in fc_norm or fc_norm in uc_norm):
                if str(fc) not in matched_companies:
                    matched_companies.append(str(fc))
    if matched_companies:
        score += 25.0
        reasons.append(f"Both worked at {', '.join(matched_companies)}.")

    f_skills_list = [s.strip() for s in str(founder_row.get("skills", "")).split(",") if s.strip()]
    f_skills_norm = {_normalize(s): s for s in f_skills_list}
    shared_skills: list[str] = []
    for us in user_skills:
        us_norm = _normalize(us)
        if us_norm in f_skills_norm:
            shared_skills.append(f_skills_norm[us_norm])
        else:
            for fk, fv in f_skills_norm.items():
                if us_norm and fk and (us_norm in fk or fk in us_norm) and fv not in shared_skills:
                    shared_skills.append(fv)

    sector = str(founder_row.get("sector", "")).strip()
    sector_norm = _normalize(sector)
    sector_match = any(
        _normalize(ui) in sector_norm or sector_norm in _normalize(ui)
        for ui in user_interests
        if ui.strip()
    )

    skill_pts = min(15.0, len(shared_skills) * 5.0)
    sector_pts = 10.0 if sector_match else 0.0
    score += skill_pts + sector_pts

    if shared_skills:
        reasons.append(f"Shared skills: {', '.join(shared_skills[:4])}.")
    if sector_match:
        reasons.append(f"Sector alignment in {sector}.")

    sem_pts = round(max(0.0, min(1.0, semantic_sim)) * 20.0, 2)
    score += sem_pts
    if semantic_sim >= 0.35:
        reasons.append(f"Strong profile alignment ({semantic_sim:.2f} semantic similarity).")

    if not reasons:
        reasons.append(f"Relevant {sector} startup ({founder_row.get('startup_name', '')}) in {founder_row.get('city', '')}.")

    return round(score, 2), reasons


def rank_founders_for_user(
    conn: sqlite3.Connection,
    user_id: int,
    top_k: int = 10,
) -> list[dict[str, Any]]:
    """Compute, persist, and return top_k ranked founder matches for user_id."""
    user_row = conn.execute("SELECT * FROM user_profile WHERE id = ?", (user_id,)).fetchone()
    if not user_row:
        raise ValueError(f"User profile {user_id} not found")

    user_profile = {
        "id": user_row["id"],
        "education": json.loads(user_row["education"]),
        "companies": json.loads(user_row["companies"]),
        "skills": json.loads(user_row["skills"]),
        "interests": json.loads(user_row["interests"]),
        "raw_cv_text": user_row["raw_cv_text"],
    }

    user_text = " ".join(
        [
            " ".join(user_profile["education"]),
            " ".join(user_profile["companies"]),
            " ".join(user_profile["skills"]),
            " ".join(user_profile["interests"]),
            user_profile["raw_cv_text"][:1000],
        ]
    ).strip()

    rows = conn.execute(
        """
        SELECT f.*, s.name AS startup_name, s.domain, s.sector, s.stage, s.city,
               s.description, s.why_work_here, s.source_url AS startup_source_url
        FROM founders f
        JOIN startups s ON s.id = f.startup_id
        ORDER BY f.id
        """
    ).fetchall()

    founder_dicts = [dict(r) for r in rows]
    founder_texts = [
        f"{r['name']} {r['role']} {r['college']} {r['past_companies']} {r['skills']} {r['bio']} "
        f"{r['startup_name']} {r['sector']} {r['description']} {r['why_work_here']}"
        for r in founder_dicts
    ]

    sims = compute_semantic_similarities(user_text, founder_texts)

    scored: list[dict[str, Any]] = []
    for f_dict, sim in zip(founder_dicts, sims):
        total_score, reasons = score_founder(user_profile, f_dict, sim)
        scored.append(
            {
                "user_id": user_id,
                "founder_id": f_dict["id"],
                "score": total_score,
                "reasons": reasons,
                "founder": f_dict,
            }
        )

    scored.sort(key=lambda x: x["score"], reverse=True)

    conn.execute("DELETE FROM matches WHERE user_id = ?", (user_id,))
    for item in scored:
        conn.execute(
            """
            INSERT INTO matches (user_id, founder_id, score, reasons)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, item["founder_id"], item["score"], json.dumps(item["reasons"])),
        )
    conn.commit()

    return scored[:top_k]
