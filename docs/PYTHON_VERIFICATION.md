> Historical local verification for the Python edition on December 20, 2026. See ENGINEERING_REPORT.md for the current public edition and deployment status.

# Python edition verification record — CareerLens AI

**Verification date:** December 20, 2026 (workspace local date, Asia/Calcutta). Database/report timestamps use UTC and may show December 19 for the same session.
**Delivery:** newly implemented local application and deployment-ready repository. GitHub publishing and a public cloud deployment are separate pending steps; no live URL is fabricated.

## 1. Implemented functionality

All eleven requested product modules are implemented across eight dedicated navigation pages:

- Professional dashboard with real session metrics, recent summaries, next actions, and clearly labeled workflow progress.
- PDF, DOCX, TXT, and manual text resume input; source review and correction; tentative structured extraction of name, contacts, education/college/degree/grades, skills/languages, projects, certifications, and internships/experience.
- Nine transparent completeness checks, weak bullets, normalized repeated statements, and text readability/structure observations. Student projects can satisfy the experience check.
- Job metadata and parsing, required/preferred skill editing, grouped technologies, education and experience observations.
- Configurable weighted matching, TF-IDF/cosine technical similarity, contextual project coverage, degree-level relevance, evidence excerpts, effective weights, and missing-input handling.
- Interactive gaps separated into contextual evidence, mentions only, missing required evidence, and missing preferred evidence; topics and practice exercises.
- Prioritized 7/30-day roadmaps, capacity backlog, CSV download, session-only completion tracking.
- Comparison of up to five jobs using one resume and shared weights.
- Gap-linked project options with problem, stack, features, concepts, difficulty, and an extension suggestion when existing work overlaps.
- Multipage PDF reports generated in memory with identity/contact fields excluded.
- Explicit summary saving, private recovery key, SQLite persistence, isolated retrieval, and deletion controls.

## 2. Verification performed

| Area | Evidence |
|---|---|
| Startup | Actual Streamlit process started and dashboard rendered in Chromium |
| PDF | Generated multipage fixture plus real browser upload of checked-in synthetic PDF |
| DOCX | Paragraph/table-order test plus real browser DOCX upload |
| TXT/manual | UTF-8 parser tests, editable text UI, browser TXT/pasted input |
| Validation | Invalid extensions/signatures, empty text/file, size limit, binary TXT, malformed PDF/DOCX |
| Parser abuse boundaries | Password-protected PDF, page limit, DOCX expanded archive limit |
| Extraction | Known alias sets, Java/JavaScript/C++ boundaries, duplicates, negated/learning mentions, no invented absent fields |
| Scoring | Exact 67.0 arithmetic example; 66.7 renormalization example; invalid weights; unavailable totals; expected gaps |
| Counterfactual inputs | Name, institution, grade, age/gender/religion text changes leave tested technical score unchanged |
| Learning | Gap priorities, 7/30-day plan lengths and grounding, project-overlap extension behavior |
| Comparison | Sensible ordering on controlled jobs and four-role browser comparison |
| Database | Insert/reopen/read, transaction rollback, foreign keys, injection-like title, owner isolation, delete/cascade |
| PDF report | Opens with PyMuPDF, multipage content, date and roadmap, escaped markup, contact omission |
| UI | AppTest navigation, matching, save, fresh-session isolation, key recovery, deletion, clearing session |
| Browser | Actual upload → review → match → report download → history → delete; chart/roadmap/comparison pages |
| Visual review | Actual dashboard, result, gap, and 390px mobile screenshots inspected |

The browser journey is automated through actual Chromium widgets and accompanied by screenshot review. It is not a claimed independent human usability study.

## 3. Automated results

Latest completed suite: **57 tests passed**, **97% statement coverage** across `modules/`, `database/`, and `utils/`. This coverage deliberately excludes UI display code and does not imply NLP accuracy or defect-free behavior.

Commands:

```powershell
.\.venv\Scripts\python.exe -m pytest -q --cov=modules --cov=database --cov=utils --cov-report=term-missing --junitxml=artifacts/test-results.xml
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe scripts/browser_check.py
```

Ruff: passed. Dependency compatibility: `No broken requirements found`. Real-browser journey: passed; detailed check list is generated in ignored `artifacts/browser-check.json`. JUnit results and the downloaded sample report are also under ignored `artifacts/`. Screenshots suitable for Git are under `assets/screenshots/` and contain synthetic data only.

Release review: 67 tracked files checked; all local Markdown links resolve; exactly 100 sequential viva entries exist; no ignored runtime/private paths or recognized credential patterns are tracked. `git diff --cached --check` passed. This limited scan supplements review rather than proving arbitrary private information cannot exist.

Tests caught initial harness issues in relative AppTest paths and browser interaction timing with Streamlit rerenders. The harness now uses an absolute app path, visible widget labels, and waits for script completion before interacting with subsequent page contents. Product review also led to excluding recognized identity/institution headers from skill scoring, invalidating old comparison results when weights change, and automatic mobile sidebar behavior.

## 4. Technologies and environment

Tested locally on Windows with **Python 3.13.14** and Chrome via Playwright. Direct runtime versions:

| Package | Version |
|---|---|
| Streamlit | 1.68.0 |
| scikit-learn | 1.10.0 |
| PyMuPDF | 1.28.2 |
| python-docx | 1.2.0 |
| Pandas | 2.3.3 |
| NumPy | 2.5.5 |
| ReportLab | 4.5.1 |
| Altair | 6.4.0 |

SQLite is accessed through Python's standard library. Pytest 9.2.0, pytest-cov 7.1.0, Playwright 1.66.1, and Ruff 0.17.8 support verification. No API keys, remote AI calls, NLTK corpus downloads, trained hiring model, or fake authentication system are present. Exact installed packages are captured in `requirements-lock.txt`.

## 5. Database design

Six tables: `job_descriptions` (role metadata only), `analysis_history`, `analysis_results`, `skill_categories`, `skills`, and `extracted_skills`. UUID analysis/job keys and composite analysis-component/analysis-skill keys identify records. Foreign keys are enabled per connection; checks constrain scores and statuses. Transactions make save/delete atomic. Owner-hash predicates isolate history. An index covers owner and time. Schema version is 1.

Raw files, raw resume/job text, names, emails, phone numbers, and company fields are omitted from saved summaries. User-entered role titles are saved, so users are told not to put personal details in them. Stored snapshots are immutable. A correction creates a new analysis instead of overwriting the old one. The ER diagram is in `ARCHITECTURE.md` and the HOD document.

## 6. Known bugs and practical limits

No unresolved application failure was observed in the completed test and browser journeys. This is bounded verification, not a guarantee of zero bugs.

Known limits: English/finite-catalog extraction; heuristic headings and negation; no scanned-document OCR; possible ambiguous short aliases; text-only formatting observations; no factual/proficiency verification; simple degree levels without full discipline/equivalence logic; experience requires human review; overlapping score signals and pair-specific IDF; Latin-only PDF font coverage; heuristic project overlap; session-only task progress; no production parser sandbox, CPU timeout, rate limiter, or full account system.

The synthetic backend example produced **56.5/100** with required coverage `0.8`, preferred coverage `0`, similarity `0.40298220897396103`, project coverage `3/7`, and degree relevance `1`. Required REST API evidence was missing; Docker/PostgreSQL preferred evidence was missing. This is a fixture result, not a candidate outcome or accuracy measurement.

## 7. Deployment status

**Local:** started and browser-verified at `http://127.0.0.1:8517`. The development server was left running at handoff; if the process or host restarts, use the command below.

**Streamlit Community Cloud:** configuration and instructions prepared; **not deployed**, so no public URL or hosted Linux verification is claimed. No available Linux/WSL distribution was identified for local Linux runtime verification. GitHub Actions is configured for Ubuntu/Python 3.13, but has not run remotely.

SQLite persistence is verified locally. Hosted local disk is not promised durable, and recovery keys cannot recover a lost database. The deployment runbook requires testing the actual assigned public URL before calling deployment complete.

## 8. GitHub publishing status

A local Git repository on `main` is prepared with ignore rules. No GitHub repository was created or pushed, in accordance with the requirement for explicit publishing authorization. Only synthetic samples/screenshots are included. No remote URL is invented. Review the actual final commit/status through Git; the repository's own history is the source of truth.

## 9. Exact local commands

With the environment already created in this workspace:

```powershell
Set-Location <project-directory>
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1 --server.port=8517
```

For a fresh checkout:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## 10. Remaining manual steps

1. Review the local app, screenshots, and evaluation materials.
2. Explicitly authorize GitHub publication if desired. After authorization, authenticate with `gh auth login`, then use `gh repo create careerlens-ai --public --source=. --remote=origin --push` from the project directory.
3. In Streamlit Community Cloud, select the real repository, branch `main`, entry `app.py`, and Python 3.13; deploy and follow `DEPLOYMENT.md` to verify the real public URL.
4. Retain the history recovery key and downloaded reports if using local history. Choose durable storage before promising persistent college-wide hosted history.


## Acceptance checklist

- [x] Application starts successfully.
- [x] Resume upload, PDF, DOCX, TXT, and manual text work.
- [x] Resume review and job requirement analysis work.
- [x] Skill extraction and explainable matching work.
- [x] Missing evidence detection and interactive gap display work.
- [x] Learning roadmaps and project suggestions work.
- [x] Multiple-job comparison works.
- [x] PDF report generation and actual download work.
- [x] Local SQLite history, isolation, key recovery, and deletion work.
- [x] Automated tests pass; Ruff and dependency checks pass.
- [x] README, architecture/data-flow/ER diagrams, and development record exist.
- [x] HOD evaluation document exists.
- [x] Exactly 100 viva answers exist in the requested categories.
- [x] Five-minute demo, two-minute introduction, one-minute algorithm explanation, and officer/interviewer question lists exist.
- [x] Streamlit deployment configuration and GitHub-ready CI exist.
- [x] Source and sample review excludes secrets, private resumes, and local databases from Git.
- [ ] GitHub publishing — pending explicit authorization.
- [ ] Live deployment verification — not applicable yet; no deployment performed.

The local software deliverable is verified. Publication and hosted acceptance remain explicitly open.
