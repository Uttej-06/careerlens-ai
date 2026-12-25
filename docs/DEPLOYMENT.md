# Deployment runbook

Target: **GitHub Pages with actual browser-side MiniLM inference**. The Python/Streamlit edition remains separately runnable; Pages does not execute `app.py`.

## Authentication and review

Owner: `Uttej-06`. Use GitHub CLI's credential store. Never put credentials in files, remote URLs, workflow variables, or command arguments. Revoke any token pasted into a conversation. The owner explicitly authorized publication.

```powershell
gh auth status
gh api user --jq .login
```

The result must be `Uttej-06`. Use `gh auth login --hostname github.com --web` if necessary.

```powershell
cd web
npm ci
npm test
npm run build
npm audit
cd ..
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe scripts/release_check.py
git diff --cached --check
```

Review author identity, staged paths, samples/screenshots, and documents. Exclude private resumes, databases, artifacts, environments, node_modules, and credentials.

## Pages release

1. Create/push `Uttej-06/careerlens-ai`, public, branch `main`.
2. Enable Pages with GitHub Actions as the build source.
3. `.github/workflows/pages.yml` installs Node 24 dependencies, tests, builds, runs all three Chrome journeys on a production preview, and deploys `web/dist` only after they pass.
4. Read the actual URL from the Pages API/deployment. Verify it in a fresh browser before calling the release complete.
5. If first-time email verification or organization policy blocks Pages, complete that requirement through GitHub; do not fabricate success.

Vite base path is `/careerlens-ai/`. A repository rename requires updating it.

`npm run build` first runs `web/scripts/prepare-model.mjs`. It downloads pinned model files, verifies upstream checksums, and copies the locked WASM runtime into ignored `web/public/models` and `web/public/runtime` directories. Vite includes these files in `web/dist`. No credentials are needed. Upstream licenses and notices are shipped with the assets. Windows downloads use PowerShell's TLS validation; Linux uses curl. Neither disables certificate verification.

## Live verification

```powershell
$env:CAREERLENS_PUBLIC_URL = '<actual Pages URL>'
.\.venv\Scripts\python.exe scripts/public_browser_check.py
.\.venv\Scripts\python.exe scripts/public_regression_check.py
.\.venv\Scripts\python.exe scripts/public_options_audit.py
```

Actual Chrome uploads synthetic PDF/DOCX/TXT, runs real MiniLM inference, downloads/opens a PDF, compares four roles with the model, retrieves six section-review passages, saves/deletes history, and checks a 390px screen. It records results and network hosts under ignored artifacts.

The regression journey blocks external model/CDN domains while loading real local embeddings, checks automatic upload results and retained filenames, invalidates stale resume/job/skill results, and exercises blocked model assets followed by a successful retry.

The options audit covers every workspace, empty and partial forms, invalid files and weights, comparison limits and ties, selected-duration PDF/CSV exports, progress controls, storage corruption/full-storage errors, cancellation, and mobile navigation. CI retains its JSON verification artifacts for seven days.

## Costs, privacy, and limits

No paid inference API or continuously running model server is required. Public GitHub Pages is available for public repositories subject to GitHub's usage limits/policies. Model downloads, browser CPU, and memory also have limits. There is no unlimited hosting guarantee.

First use downloads runtime/model assets; subsequent visits may use browser cache. Visitors need a current browser with sufficient memory. Browser summaries are local, not durable synchronized cloud accounts.

## Optional Streamlit hosting

The Python edition can separately use Streamlit Community Cloud with `app.py`, `requirements.txt`, and Python 3.13. It uses TF-IDF/rules rather than MiniLM. SQLite is local to that host and not guaranteed durable. A successful Pages deployment does not imply a Streamlit deployment occurred.
