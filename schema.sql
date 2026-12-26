-- ============================================================================
-- Smart Resume Analyzer — SQL-Generated NLP & Analytics Schema (SQLite)
-- ============================================================================

CREATE TABLE IF NOT EXISTS domains (
    domain_key TEXT PRIMARY KEY,
    label      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS domain_detect_terms (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    domain_key TEXT NOT NULL,
    term       TEXT NOT NULL,
    UNIQUE(domain_key, term),
    FOREIGN KEY(domain_key) REFERENCES domains(domain_key)
);

CREATE TABLE IF NOT EXISTS domain_skills (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    domain_key TEXT NOT NULL,
    skill      TEXT NOT NULL,
    UNIQUE(domain_key, skill),
    FOREIGN KEY(domain_key) REFERENCES domains(domain_key)
);

CREATE TABLE IF NOT EXISTS job_roles (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    domain_key TEXT NOT NULL,
    title      TEXT NOT NULL,
    UNIQUE(domain_key, title),
    FOREIGN KEY(domain_key) REFERENCES domains(domain_key)
);

CREATE TABLE IF NOT EXISTS job_skills (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    domain_key TEXT NOT NULL,
    job_title  TEXT NOT NULL,
    skill      TEXT NOT NULL,
    UNIQUE(domain_key, job_title, skill)
);

CREATE TABLE IF NOT EXISTS nlp_lexicon (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT NOT NULL, -- action_verb | professional | analytical | leadership | scope_indicator | soft_skill
    term     TEXT NOT NULL,
    UNIQUE(category, term)
);

CREATE TABLE IF NOT EXISTS resume_analyses (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    file_name             TEXT NOT NULL,
    detected_domain       TEXT NOT NULL,
    domain_key            TEXT NOT NULL,
    has_jd                INTEGER NOT NULL DEFAULT 0,
    match_score           INTEGER NOT NULL,
    communication_score   INTEGER NOT NULL,
    clarity_score         INTEGER NOT NULL,
    vocabulary_score      INTEGER NOT NULL,
    professionalism_score INTEGER NOT NULL,
    grammar_score         INTEGER NOT NULL,
    achievement_count     INTEGER NOT NULL,
    experience_depth      INTEGER NOT NULL,
    improvement_tip       TEXT NOT NULL,
    created_at            TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS analysis_keywords (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER NOT NULL,
    keyword     TEXT NOT NULL,
    status      TEXT NOT NULL, -- MATCHED | MISSING
    FOREIGN KEY(analysis_id) REFERENCES resume_analyses(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS analysis_gaps (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER NOT NULL,
    gap_type    TEXT NOT NULL, -- HARD_SKILL | SCOPE | SOFT_SKILL
    term        TEXT NOT NULL,
    FOREIGN KEY(analysis_id) REFERENCES resume_analyses(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS analysis_recommendations (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER NOT NULL,
    job_title   TEXT NOT NULL,
    confidence  INTEGER NOT NULL,
    FOREIGN KEY(analysis_id) REFERENCES resume_analyses(id) ON DELETE CASCADE
);
