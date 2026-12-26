import os
import re
import sqlite3
from utils.domain import DOMAINS, SENIORITY_KEYWORDS

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "resume_analyzer.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")

ACTION_VERBS = [
    "developed", "designed", "implemented", "led", "managed", "created",
    "built", "optimized", "improved", "delivered", "achieved", "launched",
    "architected", "engineered", "deployed", "orchestrated", "spearheaded",
    "established", "transformed", "automated", "integrated", "configured",
    "mentored", "coordinated", "drove", "generated", "produced",
]

TONE_INDICATORS = {
    "professional": ["collaborated", "strategic", "results-driven", "cross-functional"],
    "analytical": ["analyzed", "evaluated", "quantified", "measured"],
    "leadership": ["supervised", "directed", "mentored", "coached"],
}

SCOPE_INDICATORS = [
    "production", "production-grade", "enterprise", "enterprise-level",
    "global", "worldwide", "international", "multi-country",
    "large-scale", "high-volume", "high-traffic",
    "millions of", "billions of", "thousands of users",
    "cross-border", "multi-region", "distributed",
    "at scale", "multi-million", "multi-billion",
    "fortune 500", "enterprise-wide", "organization-wide",
]

SOFT_SKILL_INDICATORS = [
    "cross-functional", "stakeholder management", "vendor management",
    "team leadership", "mentoring", "collaboration",
    "client-facing", "client management", "customer presentation",
    "strategic planning", "roadmap", "decision making",
    "project management", "scrum master", "negotiation",
    "conflict resolution", "executive communication",
    "change management", "agile transformation",
    "c-level presentation", "board reporting",
]


def _regexp_word(term, text_lower):
    if not term or not text_lower:
        return 0
    pattern = r"(?<!\w)" + re.escape(term.lower()) + r"(?!\w)"
    return 1 if re.search(pattern, text_lower) else 0


def _regex_count(term, text_lower):
    if not term or not text_lower:
        return 0
    pattern = r"(?<!\w)" + re.escape(term.lower()) + r"(?!\w)"
    return len(re.findall(pattern, text_lower))


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.create_function("REGEXP_WORD", 2, _regexp_word)
    conn.create_function("REGEX_COUNT", 2, _regex_count)
    return conn


def init_db():
    conn = get_connection()
    try:
        with open(SCHEMA_PATH, encoding="utf-8") as f:
            conn.executescript(f.read())

        existing = conn.execute("SELECT COUNT(*) FROM domains").fetchone()[0]
        if existing == 0:
            for d_key, d_data in DOMAINS.items():
                conn.execute(
                    "INSERT OR IGNORE INTO domains (domain_key, label) VALUES (?, ?)",
                    (d_key, d_data["label"]),
                )
                for term in d_data.get("detect", []):
                    conn.execute(
                        "INSERT OR IGNORE INTO domain_detect_terms (domain_key, term) VALUES (?, ?)",
                        (d_key, term.lower()),
                    )
                for skill in d_data.get("skills", []):
                    conn.execute(
                        "INSERT OR IGNORE INTO domain_skills (domain_key, skill) VALUES (?, ?)",
                        (d_key, skill.lower()),
                    )
                for job_title, job_info in d_data.get("jobs", {}).items():
                    conn.execute(
                        "INSERT OR IGNORE INTO job_roles (domain_key, title) VALUES (?, ?)",
                        (d_key, job_title),
                    )
                    for skill in job_info.get("skills", []):
                        conn.execute(
                            "INSERT OR IGNORE INTO job_skills (domain_key, job_title, skill) VALUES (?, ?, ?)",
                            (d_key, job_title, skill.lower()),
                        )

            for verb in ACTION_VERBS:
                conn.execute(
                    "INSERT OR IGNORE INTO nlp_lexicon (category, term) VALUES ('action_verb', ?)",
                    (verb.lower(),),
                )
            for cat, terms in TONE_INDICATORS.items():
                for term in terms:
                    conn.execute(
                        "INSERT OR IGNORE INTO nlp_lexicon (category, term) VALUES (?, ?)",
                        (cat, term.lower()),
                    )
            for term in SCOPE_INDICATORS:
                conn.execute(
                    "INSERT OR IGNORE INTO nlp_lexicon (category, term) VALUES ('scope_indicator', ?)",
                    (term.lower(),),
                )
            for term in SOFT_SKILL_INDICATORS:
                conn.execute(
                    "INSERT OR IGNORE INTO nlp_lexicon (category, term) VALUES ('soft_skill', ?)",
                    (term.lower(),),
                )
            conn.commit()
    finally:
        conn.close()


def sql_detect_domain(resume_text):
    init_db()
    text_lower = (resume_text or "").lower()
    conn = get_connection()
    try:
        row = conn.execute(
            """
            SELECT d.domain_key, d.label, COUNT(DISTINCT t.term) AS hits
            FROM domains d
            JOIN domain_detect_terms t ON d.domain_key = t.domain_key
            WHERE REGEXP_WORD(t.term, ?) = 1
            GROUP BY d.domain_key, d.label
            ORDER BY hits DESC, d.domain_key ASC
            LIMIT 1
            """,
            (text_lower,),
        ).fetchone()
        if row:
            return row["domain_key"], row["label"], row["hits"]
        fallback = conn.execute("SELECT domain_key, label FROM domains WHERE domain_key = 'business'").fetchone()
        return (fallback["domain_key"], fallback["label"], 0) if fallback else ("business", "Business & Management", 0)
    finally:
        conn.close()


def sql_extract_skills(text, domain_key):
    init_db()
    text_lower = (text or "").lower()
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT DISTINCT skill
            FROM domain_skills
            WHERE domain_key = ? AND REGEXP_WORD(skill, ?) = 1
            ORDER BY skill ASC
            """,
            (domain_key, text_lower),
        ).fetchall()
        return [r["skill"] for r in rows]
    finally:
        conn.close()


def sql_match_jd_skills(resume_text, jd_text, domain_key):
    init_db()
    r_lower = (resume_text or "").lower()
    j_lower = (jd_text or "").lower()
    conn = get_connection()
    try:
        matched_rows = conn.execute(
            """
            SELECT skill FROM domain_skills WHERE domain_key = ? AND REGEXP_WORD(skill, ?) = 1
            INTERSECT
            SELECT skill FROM domain_skills WHERE domain_key = ? AND REGEXP_WORD(skill, ?) = 1
            ORDER BY skill ASC
            """,
            (domain_key, r_lower, domain_key, j_lower),
        ).fetchall()

        missing_rows = conn.execute(
            """
            SELECT skill FROM domain_skills WHERE domain_key = ? AND REGEXP_WORD(skill, ?) = 1
            EXCEPT
            SELECT skill FROM domain_skills WHERE domain_key = ? AND REGEXP_WORD(skill, ?) = 1
            ORDER BY skill ASC
            """,
            (domain_key, j_lower, domain_key, r_lower),
        ).fetchall()

        return [r["skill"] for r in matched_rows], [r["skill"] for r in missing_rows]
    finally:
        conn.close()


def sql_get_all_domain_skills(domain_key):
    init_db()
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT skill FROM domain_skills WHERE domain_key = ? ORDER BY skill ASC",
            (domain_key,),
        ).fetchall()
        return [r["skill"] for r in rows]
    finally:
        conn.close()


def sql_lexicon_counts(text):
    init_db()
    text_lower = (text or "").lower()
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT category, COALESCE(SUM(REGEX_COUNT(term, ?)), 0) AS total_hits
            FROM nlp_lexicon
            GROUP BY category
            """,
            (text_lower,),
        ).fetchall()
        return {r["category"]: int(r["total_hits"]) for r in rows}
    finally:
        conn.close()


def sql_find_gaps(resume_text, jd_text, category):
    init_db()
    r_lower = (resume_text or "").lower()
    j_lower = (jd_text or "").lower()
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT term
            FROM nlp_lexicon
            WHERE category = ?
              AND REGEXP_WORD(term, ?) = 1
              AND REGEXP_WORD(term, ?) = 0
            ORDER BY term ASC
            """,
            (category, j_lower, r_lower),
        ).fetchall()
        return [r["term"] for r in rows]
    finally:
        conn.close()


def sql_recommend_jobs(resume_text, domain_key):
    init_db()
    text_lower = (resume_text or "").lower()

    # Seniority detection
    seniority = ""
    scores = {}
    for keyword, level in SENIORITY_KEYWORDS.items():
        if keyword in text_lower:
            scores[level] = scores.get(level, 0) + 1
    if scores:
        seniority = max(scores, key=scores.get)
    else:
        years_match = re.findall(r"(\d+)\+?\s*years?", text_lower)
        if years_match:
            max_years = max(int(y) for y in years_match)
            if max_years >= 10:
                seniority = "Senior"
            elif max_years >= 5:
                seniority = "Mid-Level"
            elif max_years >= 2:
                seniority = "Junior"

    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT r.title,
                   SUM(CASE WHEN REGEXP_WORD(js.skill, ?) = 1 THEN 1 ELSE 0 END) AS matched_count,
                   COUNT(js.skill) AS total_skills
            FROM job_roles r
            JOIN job_skills js ON r.domain_key = js.domain_key AND r.title = js.job_title
            WHERE r.domain_key = ?
            GROUP BY r.title
            ORDER BY (CAST(matched_count AS REAL) / NULLIF(COUNT(js.skill), 0)) DESC, r.title ASC
            LIMIT 10
            """,
            (text_lower, domain_key),
        ).fetchall()

        recs = []
        for row in rows:
            total = row["total_skills"] or 1
            matched = row["matched_count"] or 0
            score = max(5, min(100, round((matched / total) * 100)))
            title = f"{seniority} {row['title']}" if seniority else row["title"]
            recs.append({"title": title, "confidence": score})
        return recs
    finally:
        conn.close()


def save_analysis(file_name, results, comm, jobs):
    init_db()
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO resume_analyses (
                file_name, detected_domain, domain_key, has_jd, match_score,
                communication_score, clarity_score, vocabulary_score,
                professionalism_score, grammar_score, achievement_count,
                experience_depth, improvement_tip
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                file_name,
                results.get("domain", "General"),
                results.get("domain_key", "business"),
                1 if results.get("has_jd") else 0,
                int(results.get("match_score", 0)),
                int(results.get("communication_score", 0)),
                int(comm.get("clarity", 0)),
                int(comm.get("vocabulary", 0)),
                int(comm.get("professionalism", 0)),
                int(comm.get("grammar", 0)),
                int(results.get("achievement_count", 0)),
                int(results.get("experience_depth", 0)),
                results.get("improvement_tip", ""),
            ),
        )
        analysis_id = cur.lastrowid

        for kw in results.get("matched_keywords", []):
            conn.execute(
                "INSERT INTO analysis_keywords (analysis_id, keyword, status) VALUES (?, ?, 'MATCHED')",
                (analysis_id, kw),
            )
        for kw in results.get("missing_keywords", []):
            conn.execute(
                "INSERT INTO analysis_keywords (analysis_id, keyword, status) VALUES (?, ?, 'MISSING')",
                (analysis_id, kw),
            )
        for term in results.get("hard_skill_gaps", []):
            conn.execute(
                "INSERT INTO analysis_gaps (analysis_id, gap_type, term) VALUES (?, 'HARD_SKILL', ?)",
                (analysis_id, term),
            )
        for term in results.get("scope_gaps", []):
            conn.execute(
                "INSERT INTO analysis_gaps (analysis_id, gap_type, term) VALUES (?, 'SCOPE', ?)",
                (analysis_id, term),
            )
        for term in results.get("soft_skill_gaps", []):
            conn.execute(
                "INSERT INTO analysis_gaps (analysis_id, gap_type, term) VALUES (?, 'SOFT_SKILL', ?)",
                (analysis_id, term),
            )
        for job in (jobs or []):
            conn.execute(
                "INSERT INTO analysis_recommendations (analysis_id, job_title, confidence) VALUES (?, ?, ?)",
                (analysis_id, job["title"], int(job["confidence"])),
            )
        conn.commit()
        return analysis_id
    finally:
        conn.close()


def get_db_stats():
    init_db()
    conn = get_connection()
    try:
        return {
            "domains": conn.execute("SELECT COUNT(*) FROM domains").fetchone()[0],
            "domain_skills": conn.execute("SELECT COUNT(*) FROM domain_skills").fetchone()[0],
            "job_roles": conn.execute("SELECT COUNT(*) FROM job_roles").fetchone()[0],
            "nlp_terms": conn.execute("SELECT COUNT(*) FROM nlp_lexicon").fetchone()[0],
            "analyses_saved": conn.execute("SELECT COUNT(*) FROM resume_analyses").fetchone()[0],
        }
    finally:
        conn.close()


def run_readonly_sql(query):
    init_db()
    q = (query or "").strip().rstrip(";")
    if not q.upper().startswith(("SELECT", "WITH", "PRAGMA")):
        raise ValueError("Only read-only SELECT, WITH, or PRAGMA queries are allowed.")
    conn = get_connection()
    try:
        cur = conn.execute(q)
        cols = [d[0] for d in cur.description] if cur.description else []
        rows = [dict(r) for r in cur.fetchall()]
        return cols, rows
    finally:
        conn.close()
