# CareerLens AI

**Analyze Your Resume. Understand Your Gaps. Get Placement Ready.**

A portfolio project by **Uttej** — [GitHub profile](https://github.com/Uttej-06).

CareerLens uses a **real pretrained MiniLM sentence-transformer** to connect resume evidence with job requirements. The public edition runs inference in your browser: no paid inference API, no API key, and no server receiving your resume text.

[**Open the live app**](https://uttej-06.github.io/careerlens-ai/) · [**GitHub repository**](https://github.com/Uttej-06/careerlens-ai)

Published and verified on December 25, 2026, including real model inference, document uploads, reports, comparison, and history deletion against the public URL. See [the engineering report](docs/ENGINEERING_REPORT.md) for measured results. The repository contains the complete public application and the retained modular Python/Streamlit implementation.

![CareerLens live dashboard](assets/screenshots/live-dashboard.png)

## What the model actually does

The app loads `Xenova/all-MiniLM-L6-v2` at revision `751bff37182d3f1213fa05d7196b954e230abad9`. The build verifies upstream file checksums and packages the model and WASM runtime on GitHub Pages. Visitors download them from the **same website**, without needing access to Hugging Face or a runtime CDN. Transformers.js executes quantized ONNX weights in a Web Worker using WebAssembly. Each short passage becomes a **384-dimensional embedding**.

Every job passage is compared with retained resume passages using cosine similarity. The UI shows the requirement, nearest resume passage, and actual cosine value. It also offers six model-driven retrieval questions across resume sections. **This is a pretrained embedding model, not a generative chatbot or a model trained to predict hiring.** The original model authors retain credit for pretraining.

Model failure is visible. There is no hidden substitution of keywords for inference. An explicit **Use rules only** option excludes semantic similarity and labels the result accordingly.

Uploading a resume immediately extracts text, displays its filename and rule review, and starts the six-question model section retrieval. A **Load MiniLM** control also checks readiness independently. The loaded indicator requires a successful embedding; failed downloads expose **Retry model loading**. Editing a resume, job, skill selection, or weights clears previous results. Job Matcher can extract and analyze the current description in one click.

Job forms start empty. Both title and description are required; examples load only when chosen. Job Comparison requires **two to five added roles** and blocks unfinished drafts. The [options audit](docs/OPTIONS_AUDIT.md) lists the tested controls and remaining limitations.

![Live model analysis with score components and retrieved evidence](assets/screenshots/live-model-match.png)

## Features

| Workspace | Capabilities |
|---|---|
| Dashboard | Actual session metrics, next actions, local summaries, owner attribution |
| Resume Analyzer | PDF/DOCX/TXT/manual input; correction; structured facts; nine basic checks; MiniLM section retrieval |
| Job Matcher | Required/preferred correction, configurable weights, actual model evidence, PDF report |
| Skill Gap Analysis | Contextual evidence, mentions only, missing required/preferred evidence, topics and exercises |
| Job Comparison | Up to five roles using shared weights and real model inference |
| Learning Roadmap | 7/30-day plans, CSV, session progress, gap-specific projects |
| Analysis History | Opt-in browser summaries and deletion; no raw resume retention |
| About Project | Model, architecture, privacy, ownership, and limitations |

**Basic checks passed** replaces the misleading “100% completeness” display. Nine passed structure checks do not imply a perfect resume, verified proficiency, or ATS acceptance.

## Scoring

| Component | Weight | Meaning |
|---|---:|---|
| Required skills | 40% | Explicit required mentions / required skills |
| Preferred skills | 15% | Explicit preferred mentions / preferred skills |
| MiniLM semantic similarity | 20% | Mean best-passage cosine for job passages, clipped below at zero |
| Project evidence | 15% | Target skills in action-based project lines / target skills |
| Degree level | 10% | Extracted degree level meets the minimum stated alternative |

```text
effective_weight_i = weight_i / sum(weights of available components)
compatibility = round(100 * sum(component_i * effective_weight_i), 1)
```

Absent requirements make a component unavailable; missing evidence for an explicit requirement gives zero coverage. Semantic similarity never converts an absent exact mention into a confirmed skill. A result of 90/100 is **not** a 90% hiring probability. Weights are engineering defaults, not learned recruitment weights.

## Architecture

```mermaid
flowchart LR
    UI[Browser interface] --> Parse[PDF.js / Mammoth / TXT]
    Parse --> Review[User reviews resume and requirements]
    Review --> Rules[Skill / qualification evidence]
    Review --> Worker[MiniLM Web Worker: local ONNX inference]
    Worker --> Evidence[384D vectors / cosine / nearest passages]
    Evidence --> Score[Explainable weighted score]
    Rules --> Score
    Score --> Plans[Gaps / roadmaps / projects]
    Score --> Report[Local PDF download]
    Score --> Save[Opt-in browser summaries]
    GitHub[GitHub Pages] --> UI
    GitHub --> Model[Checksum-verified MiniLM and WASM assets]
    Model --> Worker
```

Pages serves static files; it does **not** execute Python. Browser inference avoids a paid continuously running model server. First use needs about 38 MB of model/runtime downloads; speed/memory depend on the device. Pages usage is subject to hosting limits.

## Run the public browser app

Node.js 24 is required for development; visitors only need a current browser.

```powershell
cd web
npm ci
npm test
npm run dev
```

Production build/preview:

```powershell
npm run build
npm run preview
```

Open `/careerlens-ai/` on the printed address. GitHub Actions builds/deploys `web/dist` through `.github/workflows/pages.yml`.

## Run the Python edition

The original Python/Streamlit app is retained for Python/NLP/database demonstrations. It uses TF-IDF/rules, **not MiniLM**; SQLite history is separate from browser history.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

See [Python setup and features](docs/PYTHON_EDITION.md) and [architecture/ER diagrams](docs/ARCHITECTURE.md).

## Tests and verification

```powershell
cd web
npm test
npm run build
npm audit
cd ..
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q --cov=modules --cov=database --cov=utils
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe scripts/release_check.py
```

`scripts/public_browser_check.py` tests uploads, **actual model inference**, reports, comparison, deletion, and mobile layout in Chrome. Set `CAREERLENS_PUBLIC_URL` to test the deployed site. It does not mock inference. Results appear in the engineering report; coverage is not NLP accuracy.

`scripts/public_regression_check.py` also tests stale edits, malformed replacement uploads, persistent filenames, manual skill corrections, download failure/retry, and real inference with external model/CDN hosts blocked.

`scripts/public_options_audit.py` covers all eight workspaces, form validation, comparison limits/ties, gap filters, progress, exports, storage failures, cancellation, and mobile navigation. All three Chrome journeys run in the Pages workflow before deployment.

## Privacy and limitations

- Resume/job contents stay on the visitor's device in the public app. Network requests download code/model assets; providers receive ordinary request metadata such as IP addresses.
- Browser history is opt-in, capped at 50 summaries, and excludes raw resume/source/contact fields. Shared-browser users can access it; clearing site data may erase it.
- The Python edition uses owner-scoped SQLite and recovery keys. Histories are not synchronized.
- Limits: 5 MB upload, 30 PDF pages, 30,000 resume characters, 18,000 job characters, 180 passages per input. Oversized documents fail explicitly rather than silently omitting their tail.
- English finite-catalog extraction, heuristic headings/negation, selectable-text PDFs only, no OCR, Latin-font PDF export.
- Nearest passages can be irrelevant. Similarity does not verify skills or accomplishments; inspect source evidence.
- Contact/demographic fields are excluded from intended technical inputs, but heuristic filtering is not a universal fairness guarantee.
- Degree discipline, experience equivalence, code quality, factual accuracy, visual layout, and employer policy need human review.
- No unlimited traffic/uptime, hiring guarantee, cloud durability, or proprietary ATS replication is promised.

## Repository guide

```text
web/src/                  Public UI, parsers, MiniLM worker, scoring, reports, storage
web/tests/                Public engine unit tests
app.py, ui/               Python Streamlit presentation
modules/, utils/          Python parsing, matching, learning, reports
database/                 Normalized SQLite schema and repository
data/                     Shared taxonomy and fictional samples
tests/                    Python behavior and AppTest journeys
scripts/                  Browser journeys and release checks
docs/                     Evaluation, viva, architecture, deployment, results
.github/workflows/        Python CI and GitHub Pages deployment
```

## Evaluation and attribution

- [Public model design and hosting options](docs/PUBLIC_EDITION.md)
- [Engineering report](docs/ENGINEERING_REPORT.md)
- [HOD evaluation](docs/HOD_EVALUATION.md)
- [100 viva answers](docs/VIVA_QA.md)
- [Presentation/demo scripts](docs/DEMO_SCRIPTS.md)
- [Deployment runbook](docs/DEPLOYMENT.md)

This is Uttej's portfolio project. Third-party libraries/pretrained weights are credited to their authors. The project does not claim to have trained MiniLM or invent historical contributions. The model is Apache-2.0 licensed. Dependencies retain their licenses; the Python edition's PyMuPDF dependency has AGPL/commercial terms.
