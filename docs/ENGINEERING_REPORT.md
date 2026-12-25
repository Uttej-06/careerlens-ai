# CareerLens AI — current engineering report

Owner: **Uttej / Uttej-06**. Public-edition verification date: **December 25, 2026**.

## Features and technology

The public browser edition implements eight pages with real pretrained MiniLM passage embeddings, inspectable evidence, configurable matching, a basic resume checklist, requirement correction, gaps, 7/30-day plans, projects, job comparison, PDF reports, and opt-in local summaries. The checklist reports basic checks passed rather than “100% resume quality.” Model failures are visible; rules-only mode is explicitly labeled.

The complete Python/Streamlit edition remains available with deterministic TF-IDF/rules and owner-scoped SQLite history. It does not claim to execute MiniLM.

- Model: `Xenova/all-MiniLM-L6-v2`, revision `751bff37182d3f1213fa05d7196b954e230abad9`, q8 ONNX, 384-dimensional embeddings.
- Public runtime: Transformers.js 4.3.2, WebAssembly worker, Vite 8.4.6, PDF.js 6.5.438, Mammoth 1.13.1, jsPDF 4.2.1, JSZip, CSS.
- Python: Python 3.13, Streamlit, scikit-learn, PyMuPDF, python-docx, Pandas/NumPy, ReportLab, Altair, SQLite.
- Verification: Node test runner, Pytest/AppTest, Playwright/Chrome, Ruff, npm audit.

The model's original authors retain pretraining credit. This project integrates an existing encoder; it has not trained a hiring predictor.

## Tests and verification

- Public engine: **10 tests passed** for extraction, boundaries, score normalization, missing data, counterfactual identity inputs, semantic vectors, passage coverage, and roadmap grounding.
- Public production build: succeeded.
- Browser dependency audit: **0 vulnerabilities** at the verified installation.
- Python edition: final local rerun **57 tests passed**, **97%** core-module statement coverage.
- Actual Chrome journey against the production browser build passed PDF/DOCX/TXT upload, real MiniLM inference, PDF download, four-role model comparison, six section-retrieval questions, saved-summary deletion, and a 390px layout. No outbound POST/PUT requests or page JavaScript errors were observed.
- Ruff and staged-file whitespace checks passed. Release review found no forbidden private/runtime paths or recognized credential patterns; all local documentation links resolve and the viva has exactly 100 numbered answers.

The previous local Python record is in `PYTHON_VERIFICATION.md`. Coverage and passing software tests do not measure NLP accuracy or certify fairness/security.

## Storage design

Public history contains at most 50 opt-in browser summaries. It excludes raw resumes, contact fields, and model source passages. Shared-browser users can access it; clearing site data can erase it. It is separate from Python's six normalized SQLite tables: `job_descriptions`, `analysis_history`, `analysis_results`, `skill_categories`, `skills`, `extracted_skills`.

Python ownership uses hashed recovery keys, parameterized queries, foreign keys, and transactional save/delete. Public storage uses localStorage and explicit deletion. Neither edition promises synchronized durable cloud accounts.

## Known limitations

No OCR; finite English taxonomy; heuristic headings/negation; simple degree levels; no proficiency/factual verification, calibrated hiring probability, or proprietary ATS emulation. Embeddings may retrieve irrelevant neighbors, which are shown for review. Device CPU/memory and downloads affect runtime. Browser document/passage limits are explicit. PDF export uses a Latin font. No unlimited hosting claim is made.

## Publishing and deployment

The authenticated API confirmed account `Uttej-06`. The public repository was created at `https://github.com/Uttej-06/careerlens-ai`, and Pages was enabled using GitHub Actions. GitHub returned the Pages URL `https://uttej-06.github.io/careerlens-ai/`. Deployment and live inference verification remain pending until the workflow and live browser check complete.

## Run locally

```powershell
# Public app
cd web
npm ci
npm run dev

# Python edition, from the repository root
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Use `DEPLOYMENT.md` for GitHub Pages configuration and live verification. Hosted acceptance requires the actual URL to pass the browser journey.
