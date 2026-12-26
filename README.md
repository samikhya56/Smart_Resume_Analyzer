# Smart Resume Analyzer (Python, Streamlit & SQL-Generated NLP)

**Author:** Samikhya Pradhan  
**GitHub Repository:** https://github.com/samikhya56/Smart_Resume_Analyzer  
**Local App URL:** http://localhost:8501

The **Smart Resume Analyzer** is an intelligent web application built to help job seekers optimize their resumes for modern **Applicant Tracking Systems (ATS)**. Most companies filter resumes automatically before human review—if a resume lacks relevant keywords, measurable impact, or clear structure, it gets filtered out even when the candidate has strong potential.

This application bridges the gap between your **resume** and your **target job role** using **PyPDF parsing, Streamlit UI, and SQL-generated NLP (SQLite + Regex)**—with zero external LLM APIs required.

---

## Key Features

- **PDF & DOCX Resume Parsing:** Extracts text cleanly from PDF resumes using `pypdf` (`PdfReader`) and Word documents using `python-docx`.
- **SQL-Generated NLP Engine (`SQLite`):** Stores all 15 career domains, 326 domain skills, 139 job role skill maps, and 83 NLP lexicon terms (`action_verb`, `professional`, `analytical`, `leadership`, `scope_indicator`, `soft_skill`) inside SQLite (`data/resume_analyzer.db`) and executes keyword matching directly in SQL using `JOIN`, `INTERSECT`, `EXCEPT`, `GROUP BY`, and custom SQL regex functions (`REGEXP_WORD`, `REGEX_COUNT`).
- **ATS Compatibility & Strength Scoring:** Computes match score against an optional Job Description (or standalone resume strength across skills, readability, project depth, and quantified achievements).
- **Gap Analysis (GapLens):** Identifies **Hard Skill Gaps**, **Scope & Scale Gaps**, and **Soft Skill Gaps** using SQL queries over the NLP lexicon.
- **Communication Quality Breakdown:** Evaluates **Clarity**, **Vocabulary**, **Professionalism**, and **Grammar** using `textstat` readability metrics and SQL-backed action-verb/tone lexicon scoring.
- **Reverse ATS Job Recommendations:** Ranks the top 10 matching job titles for your detected domain with match confidence percentages.
- **SQL & NLP Database Explorer:** Persists every analysis run in SQLite (`resume_analyses`, `analysis_keywords`, `analysis_gaps`, `analysis_recommendations`) with an interactive read-only SQL query console inside the Streamlit app.

---

## Architecture & Tech Stack

| Layer | Technology | Role |
| :--- | :--- | :--- |
| **Frontend** | Streamlit + Custom CSS (`app.py`, `style.css`) | Upload UI, ATS scorecards, GapLens, Job Recommendations, SQL Explorer |
| **Backend** | Python 3.12 | Orchestration, scoring pipelines, session state |
| **Parsing** | `pypdf` (`PdfReader`), `python-docx` | Extract text from `.pdf` and `.docx` resumes |
| **NLP & Storage** | SQLite (`schema.sql`, `utils/sql_nlp.py`), `re`, `textstat` | SQL-backed domain detection, `INTERSECT`/`EXCEPT` skill matching, lexicon scoring, analysis persistence |

### Project Structure

```text
smart-resume-analyzer/
├── app.py                  # Streamlit frontend & SQL Explorer UI
├── style.css               # Custom card and badge styling
├── schema.sql              # SQLite relational DDL for NLP & analysis history
├── requirements.txt        # Python dependencies (streamlit, pypdf, python-docx, textstat)
├── start.ps1               # Windows PowerShell launcher (port 8501)
├── sample_resume.pdf       # Sample PDF resume for testing
├── .streamlit/config.toml  # Streamlit theme & upload settings
└── utils/
    ├── file_parser.py      # PyPDF & DOCX text extraction
    ├── sql_nlp.py          # SQLite database initialization, custom regex SQL functions & queries
    ├── domain.py           # Domain, skill, and job role seed definitions
    ├── nlp.py              # Communication evaluation powered by SQL NLP lexicon + textstat
    ├── scorer.py           # Dual-path ATS scoring & GapLens analysis
    └── recommender.py      # SQL-ranked reverse ATS job recommendations
```

---

## Installation & Running Locally

```bash
git clone https://github.com/samikhya56/Smart_Resume_Analyzer.git
cd Smart_Resume_Analyzer
python -m venv .venv
# On Windows PowerShell:
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Or on Windows PowerShell, simply run:
```powershell
.\start.ps1
```

Then open **http://localhost:8501** in your browser.
