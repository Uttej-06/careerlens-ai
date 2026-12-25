> This document describes the retained Python edition. The public browser edition uses a real pretrained MiniLM model; see the main README and PUBLIC_EDITION.md.

# CareerLens AI — Python/Streamlit edition

**Analyze Your Resume. Understand Your Gaps. Get Placement Ready.**

An explainable resume intelligence and placement preparation application for engineering students and placement cells. It connects resume evidence to job requirements, makes scoring inspectable, and turns evidence gaps into learning tasks. The core runs without API keys, paid APIs, or external AI services.

This is a newly implemented portfolio project. It uses deterministic NLP and rules, **not a trained hiring model**. Compatibility is not the probability of getting hired; completeness is not an employer ATS score.

![CareerLens dashboard](../assets/screenshots/dashboard.png)

## Problem and scope

Students often apply without knowing which requirements their resumes demonstrate. CareerLens offers a repeatable review workflow: upload → review extraction → correct job requirements → inspect matching evidence → practice gaps → export a report. It helps prioritize preparation while leaving proficiency and hiring decisions to people.

## Features

| Workspace | What it does |
|---|---|
| Dashboard | Actual session metrics, next actions, recent saved summaries, workflow progress |
| Resume Analyzer | PDF/DOCX/TXT/manual input; structured facts, technical skills, nine transparent completeness checks |
| Job Matcher | Required/preferred correction, role metadata, configurable weights, component contributions and source evidence |
| Skill Gap Analysis | Contextual evidence, mentions only, missing required/preferred evidence; topics and exercises |
| Job Comparison | Up to five user-supplied descriptions or four synthetic examples; shared scoring configuration |
| Learning Roadmap | 7/30-day plans, capacity backlog, session progress, CSV export, gap-based project options |
| Analysis History | Opt-in summary persistence, recovery key, isolated history, record deletion |
| About Project | Algorithm, privacy, fairness design, and limitations |

PDF reports include an analysis date, role, summary, score breakdown, missing evidence, improvements, and roadmap. Candidate identity and contact information are deliberately omitted.

## Technology actually used

Python 3.13, Streamlit and CSS, scikit-learn TF-IDF/cosine similarity, regular expressions, PyMuPDF, python-docx, Pandas, NumPy (scikit-learn numerical dependency), ReportLab, SQLite via Python's `sqlite3`, Pytest, Streamlit AppTest, Playwright/Chromium, Ruff, and Git. No NLP corpus download or ORM is required. Exact tested dependencies are recorded in `requirements-lock.txt`; runtime direct dependencies are in `requirements.txt`.

Python 3.13 is the tested and deployment target (satisfies Python 3.11+). Other interpreter versions are not claimed as verified.

## Run locally

Windows PowerShell, from the project directory:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

macOS/Linux with Python 3.13:

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

No secrets or API keys are needed. The default database is `private/history.db`; override its path with `CAREERLENS_DB_PATH`. Keep that location outside Git. The database is initialized automatically.

Use `data/sample_resumes/student.pdf`, `.docx`, or `.txt` for a fictional demonstration. The email uses `example.com`; all resume/project/grade facts are synthetic, not claims about a real candidate.

## Matching algorithm

The catalog maps explicit aliases to canonical technical skills. Boundary-aware matching keeps Java separate from JavaScript and C separate from C++. Simple negation/learning markers suppress uncertain positive claims. Users can correct required and preferred job skills before scoring.

| Component | Default weight | Definition |
|---|---:|---|
| Required | 40% | Required skills mentioned / required skills |
| Preferred | 15% | Preferred skills mentioned / preferred skills |
| Technical similarity | 20% | Cosine similarity of TF-IDF over deduplicated canonical technical tokens |
| Project evidence | 15% | Target skills in action-based project lines / all target skills |
| Qualification | 10% | 1 if extracted degree level meets the lowest stated alternative, otherwise 0 |

For available component values `c_i` in `[0,1]` and configured nonnegative weights `w_i`:

```text
effective_weight_i = w_i / sum(weights of available components)
compatibility = round(100 * sum(effective_weight_i * c_i), 1)
```

No preferred list means that component is **unavailable**, not a zero or a perfect match. No required/preferred/degree targets yields an unavailable total. A missing skill in a resume gives zero evidence for that explicit requirement. Low-information results carry a warning. Role keyword coverage is displayed separately rather than added again.

Example component values `.75, .50, .60, .50, 1.00` yield `30 + 7.5 + 12 + 7.5 + 10 = 67/100`. If preferred and qualification are unavailable and remaining values are `1, .5, 0`, the result is `100*(.4+.2*.5)/(.4+.2+.15) = 66.7`.

This implementation deliberately narrows text similarity to canonical skill tokens. Free resume prose can leak names, institutions, and demographic proxies into matching. Deduplication also limits keyword repetition effects. The tradeoff is reduced semantic understanding and overlap with skill coverage; this is documented rather than represented as sophisticated semantic AI.

## Architecture

```mermaid
flowchart LR
    U[Student / placement demo] --> UI[Streamlit pages]
    UI --> V[Validation and bounded extraction]
    V --> R[Structured resume and heuristic review]
    UI --> J[Job parser and manual correction]
    R --> M[Explainable matching engine]
    J --> M
    T[Curated skill taxonomy] --> R
    T --> J
    M --> G[Skill gaps / roadmap / project options]
    M --> P[In-memory PDF report]
    M --> H[Opt-in summary repository]
    H --> DB[(SQLite: no raw resumes)]
```

```text
app.py                   Entry point and navigation
ui/                      Pages and reusable display components
config/                  Limits, weights, algorithm version, database path
modules/                 Parsing, matching, review, gaps, roadmaps, projects, reports
database/                Schema, transactions, owner-scoped repository
utils/                   Validation, sections, degrees, score normalization
data/                    Curated taxonomy and synthetic samples
tests/                   Behavioral, security-boundary, persistence and UI tests
scripts/                 Sample generation and real-browser verification
docs/                    Architecture, HOD evaluation, viva, demos, engineering report
assets/screenshots/      Captures of the actual application using synthetic data
```

## Database design and privacy

Six normalized tables store role metadata, analysis headers, per-component results, skill categories, canonical skills, and per-analysis skill statuses. Foreign keys and transactions protect integrity; parameterized SQL handles user values. See the [ER diagram and data flow](ARCHITECTURE.md).

History saves only after clicking **Save summary to history**. Resume files, extracted text, emails, phones, candidate names, raw job descriptions, and company fields are not persisted. Job title is free text: do not put personal details in it. Reports downloaded to your computer become your responsibility.

A 256-bit randomly generated recovery key scopes history. Its SHA-256 hash is stored. Copy the key in Analysis History before leaving the session and paste it to restore access later. Anyone with that key can access its summaries; this is a capability, not account authentication. The database operator can read summaries. Deletion removes analysis rows, result/skill associations, and associated job metadata. Secure-delete is enabled, but filesystem backups are outside the app's control.

Uploaded content is data only: no `eval`, shell execution, macros, or model instructions. Uploads have a 5 MB limit, 30-page PDF limit, 100,000-character extracted text limit, and DOCX expanded archive checks. Core matching excludes candidate identity, contact details, institutions, grades, and protected attributes. Section detection is heuristic and still needs user review.

## Testing

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q --cov=modules --cov=database --cov=utils --cov-report=term-missing
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe scripts/release_check.py
```

For the real-browser journey, start Streamlit on port 8517, then run (Chrome must be installed):

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1 --server.port=8517
# In a second terminal:
.\.venv\Scripts\python.exe scripts/browser_check.py
```

Verification results and their exact scope are in [the engineering report](ENGINEERING_REPORT.md). CI is configured for Linux/Python 3.13; a configuration file is not evidence that a GitHub Actions run has occurred.

## Screenshots

![Resume analysis](../assets/screenshots/resume-analysis.png)
![Job matching](../assets/screenshots/job-match.png)
![Skill gaps](../assets/screenshots/skill-gaps.png)

## GitHub publishing and deployment

The repository is prepared locally. No GitHub repository or public deployment is claimed. Publishing requires the project owner's explicit authorization. After authorization, these commands create the real repository under the authenticated account (no invented repository URL):

```powershell
gh auth login
gh repo create careerlens-ai --public --source=. --remote=origin --push
gh repo view --web
```

If no local initial commit exists, run `git add .` and `git commit -m "Build CareerLens AI"` first. Review `git status --short` and staged files before publishing. Do not commit `.venv`, `.env`, secrets, private resumes, local databases, or generated browser reports.

For Streamlit Community Cloud: select the real GitHub repository, branch `main`, entry point `app.py`, and Python **3.13** in advanced settings. Runtime dependencies are in `requirements.txt`; `.streamlit/config.toml` supplies the theme and limits. No secret configuration is required. See [deployment and live verification steps](DEPLOYMENT.md).

**SQLite is local to the host, not durable cloud storage.** Redeploy/restart/infrastructure events can discard the database. A recovery key cannot recover a lost database. A production multi-user service would need durable storage, lifecycle controls, rate limiting, observability, and an appropriate identity design.

## Limitations and future improvements

- Selectable-text PDF support only; no OCR. Multicolumn reading order and unusual DOCX layouts may need manual correction.
- English headings and a finite technical catalog; short aliases can be ambiguous. Negation and required/preferred detection are simple rules.
- Evidence checks do not verify code quality, proficiency, factual resume claims, or hiring readiness.
- No semantic embeddings, trained recommender, employer ATS replica, interview evaluation, or calibrated employment probability.
- Degree matching handles levels and alternatives, not every equivalency, field of study, or mandatory-versus-preferred nuance. Experience is extracted for human review, not automatically scored.
- Text readability checks cannot assess visual formatting. PDF exports use a Latin font with replacement for unsupported characters.
- Project overlap detection uses title/skill overlap; users should choose an extension rather than duplicate existing work.
- Progress checkboxes are session-only. History requires the recovery key and an intact local database.
- Browser testing was performed locally; hosted Linux and public URL verification require actual deployment.

Future work: richer labeled evaluation data, ambiguity resolution, optional local OCR, multilingual fonts, durable storage, accessibility audit, calibrated ranking with consented data, and fairness testing across broader synthetic counterfactual sets.

## Evaluation material

- [HOD evaluation document](HOD_EVALUATION.md)
- [100 viva questions with answers](VIVA_QA.md)
- [Demo scripts and interview questions](DEMO_SCRIPTS.md)
- [Architecture and ER diagram](ARCHITECTURE.md)
- [Final engineering report](ENGINEERING_REPORT.md)
- [Development record](DEVELOPMENT_PLAN.md)

Third-party packages retain their own licenses. Review them before redistribution or commercial hosting; in particular, PyMuPDF has AGPL/commercial licensing terms. No new license for the owner's application source is implied by this repository.
