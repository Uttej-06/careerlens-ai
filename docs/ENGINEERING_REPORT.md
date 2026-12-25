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

### December 25 strict audit of every public workspace

Release 2.2 addresses the follow-up report of comparisons proceeding without complete fields. It removes implicit job examples, requires title/description and two-to-five added roles, preserves unfinished drafts, rejects duplicates/invalid weights, and handles ties/unavailable scores honestly. It also hardens history parsing, adds file-read cancellation, distinguishes missing requirements from no gaps, progresses roadmap practice across cycles, and exports the selected roadmap duration.

The [options audit](OPTIONS_AUDIT.md) inventories the controls, reproduced defects, test evidence, and limits, including a corrected negation bug that dropped technologies following “Machine Learning.” Local results: **23 JavaScript tests**, **57 Python tests**, **97% Python core statement coverage**, all three Chrome journeys, Ruff, production build, and zero npm audit vulnerabilities. Browser journeys now gate Pages publication.

That hosted gate exposed an intermittent MiniLM download error. Optional download-percentage tracking in the pinned library could issue overlapping ONNX GETs when Content-Length was absent. Stage-based loading status now avoids that path; the full journey asserts one cold model request and zero failed model/runtime requests. The final [Pages workflow](https://github.com/Uttej-06/careerlens-ai/actions/runs/51796289289) and [Python CI](https://github.com/Uttej-06/careerlens-ai/actions/runs/51796289303) passed for application commit `e6b7e5b`. All three Chrome scripts then passed against the live URL on December 25, 2026, including every workspace, failure/retry, reports, deletion, comparison validation, and real MiniLM inference. The fictional backend example scored **56.4/100**, with 80% required coverage, 43% project evidence and one required gap. No page JavaScript errors were observed in the successful flows. These are functional checks with synthetic fixtures, not an accuracy benchmark or a guarantee for every document/browser.

### December 25 follow-up: upload, matching state, and model loading

The user reported missing uploaded-resume feedback, an unloaded-model indicator, and unsatisfactory matching. Chrome reproduction confirmed that the original happy-path model inference worked, but the UI reset the file picker, deferred results until another click, and could retain stale results after input changes. The user's own resume was not available for diagnosis.

Version 2.1 shows the filename and rule review immediately after upload, automatically runs model section retrieval, and exposes the retrieved passages. It adds common resume heading variants, concrete bullet feedback, and correct splitting of inline required/preferred job clauses. Editing resume/job text, selected skills, or weights invalidates old results. Job matching can extract and analyze current text in one click; requirement correction uses checkboxes.

Model/runtime files now ship from Pages, with build-time checksum verification and retained upstream licenses. Visitors no longer need model-host/CDN downloads. Idle/loading/ready/failure states are distinct, retries start a fresh worker, and the loaded state requires a successful 384D embedding probe. A tokenizer metadata issue found during development of same-origin loading was fixed and retested before release.

Release checks: **13 browser-engine tests passed**, **57 Python tests passed**, **97%** core-module coverage, production build, Ruff, and **0 npm audit vulnerabilities**. Both Chrome journeys passed locally and against **https://uttej-06.github.io/careerlens-ai/**: the full upload/report/comparison/history/mobile flow, plus persistent filenames, stale edits, skill corrections, failed replacement uploads, model failure/retry, and real inference with Hugging Face/jsDelivr blocked.

The [fix deployment](https://github.com/Uttej-06/careerlens-ai/actions/runs/51793000863) and [Python CI](https://github.com/Uttej-06/careerlens-ai/actions/runs/51793000847) succeeded for commit `574aa50`. The live fictional backend example produced **56.4/100**, with 80% required coverage, 43% project evidence, and one required gap. Matching took 0.2 seconds **after** upload had already loaded the model; that timing excludes the initial download and is not a cold-start benchmark. The recorded network hosts for the full journey were the Pages origin and Google's font hosts; no model-host/CDN inference requests were needed. Current live screenshots show the revised upload and results.

### Initial publication verification

- Public engine: **10 tests passed** for extraction, boundaries, score normalization, missing data, counterfactual identity inputs, semantic vectors, passage coverage, and roadmap grounding.
- Public production build: succeeded.
- Browser dependency audit: **0 vulnerabilities** at the verified installation.
- Python edition: final local rerun **57 tests passed**, **97%** core-module statement coverage. The [hosted Ubuntu CI run](https://github.com/Uttej-06/careerlens-ai/actions/runs/51789373296) independently passed all 57 tests in 5.37 seconds, with 97% coverage, Ruff, and dependency checks.
- Actual Chrome journey against **https://uttej-06.github.io/careerlens-ai/** passed PDF/DOCX/TXT upload, real MiniLM inference, PDF download, four-role model comparison, six section-retrieval questions, saved-summary deletion, and a 390px layout. No outbound POST/PUT requests or page JavaScript errors were observed.
- The fresh live-browser model run completed in **14.1 seconds** on the test device. The fictional backend-role example scored **56.5/100**, with **80%** required coverage, **43%** project evidence, and one missing required skill (REST APIs). Five actual nearest-passage cosine values were shown. These are measured example outputs, not constants or accuracy benchmarks; visitor timings vary.
- The downloaded PDF was opened and checked for model/gap content and omission of candidate name/email. Live screenshots are committed under `assets/screenshots/live-*.png`; detailed machine-local artifacts remain ignored.
- Ruff and staged-file whitespace checks passed. Release review found no forbidden private/runtime paths or recognized credential patterns; all local documentation links resolve and the viva has exactly 100 numbered answers.

The previous local Python record is in `PYTHON_VERIFICATION.md`. Coverage and passing software tests do not measure NLP accuracy or certify fairness/security.

## Storage design

Public history contains at most 50 opt-in browser summaries. It excludes raw resumes, contact fields, and model source passages. Shared-browser users can access it; clearing site data can erase it. It is separate from Python's six normalized SQLite tables: `job_descriptions`, `analysis_history`, `analysis_results`, `skill_categories`, `skills`, `extracted_skills`.

Python ownership uses hashed recovery keys, parameterized queries, foreign keys, and transactional save/delete. Public storage uses localStorage and explicit deletion. Neither edition promises synchronized durable cloud accounts.

## Known limitations

No OCR; finite English taxonomy; heuristic headings/negation; simple degree levels; no proficiency/factual verification, calibrated hiring probability, or proprietary ATS emulation. Embeddings may retrieve irrelevant neighbors, which are shown for review. Device CPU/memory and downloads affect runtime. Browser document/passage limits are explicit. PDF export uses a Latin font. No unlimited hosting claim is made.

## Publishing and deployment

The authenticated API confirmed account `Uttej-06`. Publication and live deployment **succeeded**:

- [Public GitHub repository](https://github.com/Uttej-06/careerlens-ai), attributed to Uttej.
- [Live CareerLens AI](https://uttej-06.github.io/careerlens-ai/), served over HTTPS by GitHub Pages.
- [Successful initial Pages workflow](https://github.com/Uttej-06/careerlens-ai/actions/runs/51789373305).

The live URL was tested in Chrome with actual downloaded pretrained weights, not mocked model responses. No paid backend or inference API is configured. Pages hosts static assets and model inference runs on the visitor's device. Free hosting remains subject to provider quotas and policies; unlimited availability is not promised. The optional Python edition remains a local Streamlit application; it is not deployed on Pages.

## Acceptance and remaining steps

All requested functional acceptance areas are implemented and exercised: startup, uploads and manual text, parsing, resume/job analysis, skill extraction, explainable matching, gaps, roadmaps, comparisons, PDF reports, local SQLite history/deletion, automated tests, and documentation. Architecture/ER diagrams, HOD evaluation, 100 viva answers, demo scripts, and deployment configuration are included. The public edition additionally passed the real live model journey. No known blocking bugs remain from these checks; the limitations above still apply.

There are no remaining publication or deployment steps for visitors: share the live URL. Revoke the GitHub credential previously pasted into chat if this has not already been done. Resume data and runtime databases are excluded from Git, and only fictional fixtures/screenshots are published.

## Run locally

```powershell
# Public app
cd web
npm ci
npm run dev

# Python edition, from the repository root
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Use `DEPLOYMENT.md` for GitHub Pages configuration and repeating live verification. Changes pushed to `main` automatically run the Pages deployment workflow.
