# CareerLens AI — HOD evaluation document

**Owner: Uttej (Uttej-06).** Sections 1–16 describe the Python/Streamlit baseline. The current public edition adds pretrained MiniLM inference in the visitor's browser; see section 17 and [PUBLIC_EDITION.md](PUBLIC_EDITION.md).

**Title:** AI-Powered Resume Intelligence, Job Matching & Placement Readiness Platform
**Tagline:** Analyze Your Resume. Understand Your Gaps. Get Placement Ready.
**Scope:** New B.Tech CSE portfolio implementation. No historical work, real deployments, or candidate achievements are fabricated.

## 1. Abstract

CareerLens AI helps engineering students compare resume evidence with job requirements and plan relevant preparation. It extracts text from PDF, DOCX, TXT, or manual input; identifies explicit technical skills using a curated alias catalog; evaluates resume completeness using transparent rules; and computes an explainable compatibility score. Required and preferred skill coverage, technical TF-IDF cosine similarity, project evidence, and degree-level relevance contribute to a configurable weighted score. Evidence gaps drive 7-day and 30-day learning plans and project suggestions. Reports are downloadable as PDF, while opt-in SQLite history stores limited summaries. The application needs no paid API or external AI model. Its results are evidence-based preparation aids, not hiring predictions or replicas of proprietary ATS products.

## 2. Problem statement

Students may apply to many roles without knowing whether their resumes communicate the requested skills. Generic advice does not explain specific gaps, and opaque scores are difficult to act on. A useful system must identify evidence, show exactly why requirements match or do not match, and help students prioritize learning without confusing absent text with absent ability.

## 3. Objectives

1. Extract and review structured resume information without inventing facts.
2. Separate required and preferred job skills and let users correct the extraction.
3. Produce reproducible compatibility scores with inspectable components.
4. Distinguish contextual evidence, simple mentions, and missing evidence.
5. Generate plans and project options tied to identified gaps.
6. Compare multiple roles against the same resume.
7. Export useful reports and maintain private local summary history.
8. Demonstrate modular design, testing, security boundaries, and deployment preparation.

## 4. Existing system limitations

Manual review is time-consuming and inconsistent across reviewers. Generic keyword tools can miss aliases or reward repetition. Opaque scoring can encourage students to treat a percentage as hiring probability. Systems requiring paid APIs add cost, availability, and data-transfer concerns. These are common design issues, not claims that every commercial product has the same shortcomings; this project does not benchmark any proprietary ATS.

## 5. Proposed system

A Streamlit dashboard guides the student through uploading, reviewing, matching, understanding gaps, and practicing. Extraction and scoring are deterministic and independently testable. The student can inspect extracted information and correct required/preferred skill lists. The app minimizes persisted data and gives explicit deletion controls. It supports a live demonstration entirely with checked-in fictional documents.

## 6. Technology justification

| Technology | Reason |
|---|---|
| Python 3.13 | Strong document/NLP ecosystem and readable implementation |
| Streamlit + CSS | Fast development of interactive data workflows; no separate JS service |
| Regular expressions + curated JSON | Inspectable extraction without a model or corpus download |
| scikit-learn | Tested sparse TF-IDF vectorization and cosine similarity |
| PyMuPDF | Multipage selectable-text PDF extraction |
| python-docx | Paragraph/table-aware DOCX reading |
| Pandas / NumPy ecosystem | Tables and numerical processing |
| SQLite / sqlite3 | Transactional local persistence with minimal operational burden |
| ReportLab | Structured multipage PDF export in memory |
| Pytest / AppTest / Playwright | Unit/integration behavior, UI transitions, and real browser journey |
| Git / GitHub-ready CI | Reviewable source history and reproducible checks |

An ORM, authentication server, vector database, background queue, and LLM service would add complexity without solving the current demonstrator's core requirements. Hosting is prepared for Streamlit Community Cloud; successful live deployment is a separate verifiable milestone.

## 7. System architecture

```mermaid
flowchart LR
    UI[Streamlit UI] --> Parse[Document and job parsers]
    Parse --> Review[User review and corrections]
    Review --> Match[Pure matching engine]
    Catalog[Curated taxonomy] --> Parse
    Match --> Explain[Component scores and evidence]
    Explain --> Learn[Gaps / roadmaps / projects]
    Explain --> PDF[ReportLab PDF]
    Explain --> Repo[Summary repository]
    Repo --> DB[(SQLite)]
```

Presentation, domain logic, and persistence have separate responsibilities. Most tests exercise pure functions, so UI changes do not require changing the matching algorithm.

## 8. Data flow diagram

```mermaid
flowchart TD
    Student[Student] --> Upload[Upload / paste]
    Upload --> Validate[Validate type, size, archive, pages]
    Validate --> Extract[Extract text in memory]
    Extract --> Resume[Resume sections and skills]
    Student --> JD[Paste job and review required/preferred skills]
    Resume --> Scores[Normalize available score components]
    JD --> Scores
    Scores --> Feedback[Evidence and missing mentions]
    Feedback --> Practice[7/30-day plan and projects]
    Feedback --> Download[PDF download]
    Feedback --> Save[Explicit summary save]
    Save --> History[(Owner-scoped SQLite history)]
    Student --> Delete[Delete selected summary]
    Delete --> History
```

## 9. Database ER diagram

```mermaid
erDiagram
    job_descriptions ||--|| analysis_history : describes
    analysis_history ||--|{ analysis_results : scores
    analysis_history ||--o{ extracted_skills : records
    skill_categories ||--o{ skills : groups
    skills ||--o{ extracted_skills : identifies
```

The complete fields and keys appear in `ARCHITECTURE.md` and executable `database/schema.sql`. Six tables separate role metadata, analysis identity, component values, reusable categories, reusable skill names, and per-analysis requirement/status associations. Foreign keys, checks, composite keys, and transactional deletion maintain consistency. Raw resumes and job descriptions are not stored. Saved snapshots are immutable; corrected inputs produce a new analysis.

## 10. NLP techniques

**Normalization and aliases:** case-insensitive boundary-aware patterns map terms such as `postgres` to PostgreSQL. C, C++, and C# remain separate. Duplicates become a single canonical skill.

**Section recognition:** common English headings route source lines into education, skills, projects, experience, certifications, and achievements. Unknown layouts need manual review.

**Negation filtering:** short patterns suppress claims such as “no experience with Docker” and “learning Java.” This is a limited rule, not general language understanding.

**Evidence extraction:** each skill retains its source lines. An action word and a line of at least six words in Projects or Experience marks contextual evidence. This heuristic is not proof of proficiency.

**TF-IDF:** term frequency represents occurrence within a document; inverse document frequency reduces the relative weight of terms shared by both documents. The system deduplicates canonical technical tokens before vectorization, so raw term frequencies are 0 or 1.

Scikit-learn's smoothed IDF for term `t` is:

```text
idf(t) = ln((1 + n) / (1 + df(t))) + 1
raw_tfidf(t,d) = tf(t,d) * idf(t)
normalized_vector(d) = raw_vector(d) / ||raw_vector(d)||₂
cosine(a,b) = (a · b) / (||a||₂ * ||b||₂)
```

`n` is two documents for each comparison, and `df(t)` counts how many contain the token. This is fitted per pair, not a corpus-trained ranking model. Pair-specific IDF and changing job requirements limit comparability of scores across roles.

### Small numerical TF-IDF example

Resume technical tokens: `Python SQL`. Job technical tokens: `Python Git`.

Vocabulary order: Python, SQL, Git. With `n=2`, Python has `df=2`, giving IDF `1`. SQL and Git each have `df=1`, giving `ln(3/2)+1 ≈ 1.405465`.

```text
Resume raw vector = [1, 1.405465, 0]
Job raw vector    = [1, 0, 1.405465]
Each norm         = sqrt(1 + 1.405465²) ≈ 1.7249
Dot product       = 1
Cosine            = 1 / (1 + 1.405465²) ≈ 0.3361
```

Identical technical token sets produce cosine 1; disjoint sets produce 0. Empty job token sets make this component unavailable. Contact and demographic prose are not vectorized.

## 11. Matching algorithm and worked score

Let required skills be `R`, preferred skills `P`, resume-mentioned skills `S`, contextual project skills `Q`, and target skills `T=R∪P`.

```text
Required coverage  = |R ∩ S| / |R|
Preferred coverage = |P ∩ S| / |P|
Project evidence   = |T ∩ Q| / |T|
Similarity         = cosine(TFIDF(S), TFIDF(T))
Education          = 1 if stated degree-level minimum is evidenced, else 0
```

Each denominator must exist. A missing job degree requirement makes education unavailable. A stated degree requirement without resume evidence receives zero. Higher degree levels satisfy lower minimum levels; discipline and equivalence need human review.

Default weights: required `.40`, preferred `.15`, similarity `.20`, projects `.15`, education `.10`. Renormalize over available components and return `None` if no positively weighted component remains available.

### Fully specified illustrative example

This is an arithmetic example, not an observed candidate result. Suppose component values are `.75`, `.50`, `.60`, `.50`, and `1.00`:

| Component | Value | Weight | Points |
|---|---:|---:|---:|
| Required | .75 | .40 | 30.0 |
| Preferred | .50 | .15 | 7.5 |
| Similarity | .60 | .20 | 12.0 |
| Projects | .50 | .15 | 7.5 |
| Education | 1.00 | .10 | 10.0 |
| Total | | 1.00 | **67.0/100** |

If preferred and education are unavailable, with remaining component values required=1, similarity=.5, projects=0:

```text
Active weight sum = .40 + .20 + .15 = .75
Score = 100 * (.40*1 + .20*.5 + .15*0) / .75 = 66.7
```

These examples are asserted in automated tests. Weights are engineering defaults, not statistically learned hiring predictors. A score of 90 means high measured compatibility under the rules, not a 90% hiring chance.

## 12. Implementation details

Uploads are checked before parsing. PDF extraction supports multiple pages and rejects encrypted or unreadable documents. DOCX reading preserves paragraph/table sequence and checks archive expansion limits. TXT uses UTF-8. Reviewable structured fields include tentative name, email, phone, education, college lines, degree level, grades, skills, projects, experience/internships, and certifications.

Resume completeness uses nine equal checks; professional work is optional because projects can satisfy the experience check. Weak bullets receive action/context/outcome suggestions without invented metrics. Readability is a line/bullet heuristic rather than a reading-age model.

Roadmaps sort missing required evidence first, then mentions needing context, then missing preferred evidence. Plans use daily timeboxes, learning topics, and practice tasks. A backlog is explicit if the selected plan cannot cover all gaps. Project suggestions identify target concepts and advise extending related existing work.

PDF output uses escaped text and excludes identity/contact source fields. SQLite stores limited summaries only after explicit save. A random recovery key isolates ownership; SHA-256 hashes, not raw keys, are persisted. No account password is stored.

## 13. Testing results

The tests cover known expected extraction sets, boundary/alias precision, malformed and encrypted documents, DOCX expansion abuse, exact weighted arithmetic, unavailable inputs, skill gaps, comparisons, transaction rollback, history isolation, deletion, report validity/privacy, and Streamlit journeys. Real-browser checks exercise actual file upload and download.

The authoritative final counts, coverage, commands, environment, and observed outcomes are recorded in `ENGINEERING_REPORT.md`; do not present an earlier test run as final evidence. Screenshots are generated from synthetic inputs. Public deployment and CI execution are not claimed unless actually performed.

## 14. Limitations

Finite English catalog; heuristic headings and negation; no OCR; ambiguous short aliases; limited visual formatting analysis; no verification of proficiency; simple degree-level rules; experience requirements require human judgment; overlapping score signals; pairwise rather than corpus-wide IDF; local non-durable hosted SQLite; Latin PDF font; no production-scale parser isolation or account system. An accuracy percentage cannot be inferred from passing software tests.

## 15. Future scope

Build a consented labeled evaluation set, expand synonyms with ambiguity controls, evaluate precision/recall by skill, add optional local OCR, support Unicode PDF fonts, improve compound requirements and equivalent qualifications, add durable storage and lifecycle management, conduct accessibility and fairness audits, and evaluate ranking approaches against a validated baseline. Any future ML model should document training data, leakage controls, evaluation methodology, and failure modes.

## 16. Conclusion

CareerLens demonstrates a complete, inspectable application workflow: document processing, deterministic NLP, weighted evidence matching, actionable learning feedback, privacy-conscious persistence, reports, UI design, and testing. Its value is explaining the evidence and next steps while clearly stating where human judgment is still needed.

## 17. Current public edition: real pretrained-model inference

The public app uses Transformers.js to run `Xenova/all-MiniLM-L6-v2`, a pretrained sentence-transformer producing 384-dimensional embeddings. Quantized ONNX weights execute in a WebAssembly worker on the visitor's device. This project integrates the model; it does not claim to have pretrained it.

For each job passage, cosine similarity selects the nearest retained resume passage. The mean of these similarities, clipped below at zero, forms the 20% semantic component. Required/preferred mentions, project evidence, and degree relevance retain the remaining components. All passages and weights are visible. Inference errors remain errors; explicit rules-only mode omits the model component.

Unlike the Python baseline's technical-token TF-IDF, this pipeline compares sanitized descriptive passages. It can find related wording, but nearest neighbors may be irrelevant and do not prove proficiency. Contact/demographic filtering, factual review, qualification nuance, and human judgment remain necessary.

Basic resume checks are shown as a count rather than a perfect-quality percentage. Six fixed model-review questions retrieve passages for skills, projects, experience, outcomes, certifications, and responsibilities. The encoder does not generate advice or invent achievements.

GitHub Pages serves static files; it does not run Python. Model inference happens on the visitor's device without a paid inference API. Hosting/download/device limits remain finite. Public history is browser-local; Python SQLite remains separate. Actual model, deployment, and live-verification results are recorded in ENGINEERING_REPORT.md only after success.
