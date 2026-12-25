# Public website options audit

Date: **December 25, 2026**. Release: **2.2**. Browser: **Chrome**.

## Findings corrected

The original public site was reproduced before editing. A missing comparison title was silently replaced with “Target role.” An unfinished new-role draft could disappear while earlier example roles were compared. Job Matcher opened with an implicit sample, weights above 100% were accepted, and malformed history could disrupt navigation.

The audit also found that reports always included a seven-day roadmap regardless of the selected duration, unavailable comparisons still named a highest-ranked role, a gap-free display could hide the absence of extracted requirements, and cancellation did not cover file reading.

These behaviors are corrected. Job forms require both fields, comparisons need two to five complete added roles, drafts persist, and examples load only through explicit buttons. Duplicate roles and invalid weights are rejected before inference. Equal scores share a rank; unavailable scores have no winner. History is validated, storage errors are explained, file/model cancellation prevents late results, and reports follow the selected 7/30-day plan.

A further extraction defect was reproduced: “Machine Learning, Python, SQL” lost the Python/SQL mentions because “learning” was interpreted as an unfinished skill claim. Field names and affirmative “but/however” clauses now retain their technologies while actual “learning Python” claims remain excluded from confirmed mentions.

The new hosted browser gate also caught a model download failure. Diagnostics reproduced overlapping ONNX requests and Chrome cache-write failures during optional download-percentage tracking. The pinned library's missing-Content-Length path performs another metadata GET. Removing the optional callback preserves stage-based status, caching and real inference while avoiding those overlapping downloads. The full-journey script now requires exactly one cold ONNX request and zero failed model/runtime requests.

## Control inventory and test evidence

| Workspace | Options exercised | Local / live Chrome result |
|---|---|---|
| Dashboard | Real metrics, resume quick start, explicit sample journey, navigation, brand link, session reset | Passed |
| Resume Analyzer | PDF/DOCX/TXT, pasted text, sample loading, editing, structured review, bullet feedback, automatic/manual model review, filename persistence | Passed |
| Job Matcher | Required title/description, explicit example, extraction, required/preferred checkboxes, weights, real MiniLM, rules-only mode, evidence, PDF, save summary | Passed |
| Skill Gap Analysis | All/category filters, matched/mentioned/missing evidence, learning topics and exercises, empty requirements/category states | Passed |
| Job Comparison | Blank/partial rejection, two-to-five roles, duplicate rejection, unfinished draft guard, persistent drafts, samples, removal/clear, real model/rules comparison, equal-score priorities, unavailable rankings | Passed |
| Learning Roadmap | 7/30 days, separate progress checkboxes, progressive gap practice, project recommendations, CSV, no-plan state | Passed |
| Analysis History | Opt-in save, duplicate-save prevention, 50-summary cap, dashboard counts, single deletion, delete-all confirm/cancel, malformed data, full/blocked storage | Passed |
| About Project | Model explanation, limits, privacy, source/profile/model links with intended targets | Passed |
| Shared model controls | Load, real 384D readiness probe, automatic loading, cancel, explicit error/retry, real inference with external model/CDN hosts blocked | Passed |
| Reports | Download/open PDF, identity omission, component scores, selected 30-day roadmap; CSV contents and row count | Passed |
| Upload validation | Empty/unsupported/oversized files; invalid UTF-8; malformed, unsafe expanding and macro DOCX; unreadable, encrypted and overlong PDFs; cancelled read preserves previous resume | Passed |
| Responsive UI | 390px layout, mobile menu and navigation | Passed |

Evidence comes from three real-browser scripts:

- `scripts/public_browser_check.py`: complete upload → model → report → gaps → comparison → history journey.
- `scripts/public_regression_check.py`: stale edits, persistent filename, failure/retry, and same-origin model loading.
- `scripts/public_options_audit.py`: the controls and invalid states listed above, including deliberate storage failures and a delayed file-read cancellation.

Automated checks: **23 JavaScript tests passed**, **57 Python tests passed**, **97% Python core-module statement coverage**, Ruff clean, successful production build, and zero reported npm audit vulnerabilities at this installation. Test counts and coverage are not NLP accuracy measurements.

The Pages workflow now runs all three browser scripts against its production preview before publishing. The final [Pages build and deployment](https://github.com/Uttej-06/careerlens-ai/actions/runs/51796289289) and [Python CI](https://github.com/Uttej-06/careerlens-ai/actions/runs/51796289303) passed for application commit `e6b7e5b`.

All three scripts then passed against **https://uttej-06.github.io/careerlens-ai/** on December 25, 2026. The live full journey verified one cold ONNX download with zero failed model/runtime requests, real 384D MiniLM inference, PDF/DOCX/TXT parsing, PDF export, four-role comparison, summary deletion and mobile layout. The synthetic backend example produced **56.4/100**, with **80%** required coverage, **43%** project evidence and one required gap. Regression checks verified stale-result clearing and blocked-download recovery; the options audit exercised every row above. No page JavaScript errors occurred in the successful flows. Machine-local JSON evidence is under ignored `artifacts/live-*.json`; the refreshed public screenshot is committed under `assets/screenshots/live-model-match.png`.

## Limits of this conclusion

This is a functional audit with synthetic documents in Chrome, not a claim that every possible resume or browser has been certified. Other browsers were not separately certified. Scanned-image OCR is not implemented; PDFs need selectable text. English skill/heading extraction and degree rules are finite heuristics. Model retrieval does not prove skill proficiency or predict hiring. PDF text export has a limited character set. History remains local to the browser, and free hosting/device resources have limits.
