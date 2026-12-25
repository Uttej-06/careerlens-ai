# Development record

This is a new implementation. No previous AI Resume Skill Matcher source was found in the inspected non-hidden project paths under the workspace. Personal resume files were not opened or copied. No historical contributions are claimed.

1. Inspect workspace and interpreter; establish isolated environment and dependency files.
2. Implement bounded document parsers, curated skill taxonomy, structured resume and job extraction.
3. Implement heuristic resume review, weighted matching, evidence gaps, roadmaps, project recommendations.
4. Add private summary history, deletion, and PDF reports.
5. Build eight Streamlit pages with reviewable inputs, helpful empty states, and transparent scores.
6. Test modules, adversarial inputs, UI transitions, actual browser uploads and report download; fix defects.
7. Record verification evidence, architecture, evaluation material, 100 viva answers, and deployment procedure.
8. Prepare local Git repository. Publishing requires the user's explicit authorization. Verify a public URL only if actually deployed.

Major decisions: standard-library SQLite avoids an unnecessary ORM; pure Python regular expressions avoid downloading NLP corpora; TF-IDF is deterministic retrieval, not a trained hiring predictor. Only canonical technical evidence and degree levels enter matching, excluding names, institutions, contact details, and demographic text. Session-scoped history uses a bearer recovery key whose hash is persisted, so separate visitors cannot browse one shared history list.
