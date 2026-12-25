# Architecture and design decisions

This document describes the Python/SQLite edition. The public Pages app instead uses browser-side MiniLM inference and browser summaries; see [PUBLIC_EDITION.md](PUBLIC_EDITION.md). The ER diagram below applies to the Python edition only.

## Boundaries

The UI holds session state and displays results. Pure business modules return dictionaries and do not depend on Streamlit. Validation errors have safe public messages. Parsing exceptions are translated into useful upload errors; database exceptions are caught at UI boundaries without showing stack traces. SQLite connections are short-lived and transactional. Shared mutable data is not stored in a global cache.

`resume_parser` produces source text, tentative identity fields, recognized sections, degree levels, and skill-to-source-line evidence. `resume_analyzer` returns nine equal-weight completeness checks. `job_parser` produces canonical required/preferred skills and qualification/experience observations. `matching_engine` returns normalized components, weights, contributions, evidence, missing skills, and algorithm version. Gaps, learning plans, recommendations, and PDF output consume those results.

## Data flow diagram

```mermaid
flowchart TD
    Input[Untrusted upload or pasted text] --> Validation[Extension / signature / size / archive checks]
    Validation --> Extract[In-memory PDF, DOCX, TXT extraction]
    Extract --> Review[User reviews and corrects resume text]
    Review --> Resume[Structured resume + completeness checks]
    JD[Untrusted job description] --> Job[Job parser]
    Job --> Correct[User corrects skill requirements]
    Resume --> Match[Skill coverage + TF-IDF cosine + project + degree evidence]
    Correct --> Match
    Match --> Results[Explainable components and source evidence]
    Results --> Plan[Skill gaps / roadmap / project suggestions]
    Results --> Export[Identity-minimized PDF download]
    Results --> Consent[Explicit Save summary action]
    Consent --> Persist[(SQLite summaries)]
    Key[Recovery key] --> Scope[SHA-256 ownership filter]
    Scope --> Persist
    Persist --> History[History retrieval / deletion]
```

## ER diagram

```mermaid
erDiagram
    job_descriptions ||--|| analysis_history : "describes saved role snapshot"
    analysis_history ||--|{ analysis_results : "has components"
    analysis_history ||--o{ extracted_skills : "has evidence statuses"
    skill_categories ||--o{ skills : categorizes
    skills ||--o{ extracted_skills : identifies
    job_descriptions {
        TEXT id PK
        TEXT title
        TEXT level
        TEXT category
    }
    analysis_history {
        TEXT id PK
        TEXT owner_hash
        TEXT job_id FK
        TEXT created_at
        REAL score "nullable"
        TEXT algorithm_version
    }
    analysis_results {
        TEXT analysis_id PK,FK
        TEXT component PK
        REAL value "nullable"
        REAL weight
    }
    skill_categories {
        INTEGER id PK
        TEXT name UK
    }
    skills {
        INTEGER id PK
        TEXT name UK
        INTEGER category_id FK
    }
    extracted_skills {
        TEXT analysis_id PK,FK
        INTEGER skill_id PK,FK
        TEXT requirement
        TEXT status
    }
```

`job_descriptions` intentionally contains metadata only, despite its table name. Each saved analysis gets its own role snapshot; shared job deduplication is unnecessary for this workload. Skill categories and canonical names are reusable catalog dimensions. Composite keys prohibit duplicate skills and duplicate components per analysis. UTC ISO timestamps provide unambiguous ordering. A null score means unavailable, not zero.

`save()` is create, `list()` is scoped read, `delete()` is scoped deletion. Saved analysis snapshots are intentionally immutable: changing inputs produces a new analysis rather than updating old results and erasing the audit trail. Job and resume corrections occur before saving. There is no unnecessary generic update endpoint.

Foreign keys cascade result and skill deletion. Repository deletion removes the associated job snapshot in the same transaction. `PRAGMA user_version=1` tracks the schema; newer unsupported versions fail rather than being silently overwritten. A future schema change must include a migration.

## Decisions a third-year student should understand

1. **SQLite instead of a server database:** easy local setup and transactions suit a demonstrator. It does not create durable multi-instance cloud storage.
2. **sqlite3 instead of SQLAlchemy:** six small tables and a narrow repository do not need an ORM. Values are always passed as parameters.
3. **Rules instead of a downloaded language model:** reproducible, inexpensive, inspectable, offline core operation. Rules sacrifice language understanding and need explicit limitations.
4. **Technical TF-IDF instead of unrestricted prose:** restrict the score to technical content and reduce identity leakage. It is a retrieval measure, partially redundant with coverage.
5. **Deduplicated canonical tokens:** aliases converge; repeating Python a thousand times does not improve similarity.
6. **Separate partial evidence:** a skills-list mention supports coverage, but contextual project evidence is reported separately. Neither proves proficiency.
7. **Unavailable versus zero:** absent job requirements cannot justify either punishment or credit. Missing resume evidence for a stated requirement is zero evidence.
8. **No employment penalty:** academic projects can satisfy the resume's projects-or-experience completeness check. Internship targeting is normal.
9. **Recovery capability instead of fake login:** random per-session secrets isolate summaries without inventing accounts. This has explicit limitations and is not enterprise identity management.
10. **In-memory documents:** no uploads directory or temporary resume files are necessary. Extracted content is never evaluated as code or model instructions.

## Security boundaries and limits

Limits: 5 MB uploaded file, 30 PDF pages, 100,000 text characters, 1,000 DOCX archive entries, 20 MB total DOCX expanded size. Signature checks complement extension checks. Password-protected PDF and macros are rejected. DOCX uses the library's XML parser; archives are never extracted to disk.

These guards reduce common abuse, not all parser vulnerabilities. Native PDF parsing is not isolated in a separate worker and has no hard CPU timeout. Internet-scale operation would require process isolation, rate limits, tighter resource budgets, dependency monitoring, and operational controls.

UI HTML uses static templates or escaped chip labels. Report paragraphs XML-escape user-derived strings. User values never form shell commands or SQL syntax. Database summaries remain readable to a host administrator. SHA-256 protects the random recovery key at rest; this is not encryption of the summaries or password hashing for low-entropy passwords.

No demographics enter the intended scoring schema. The tests cover changing names, college, grades, age, religion and gender. A finite test set cannot establish universal fairness, particularly when a user places ambiguous words in technical sections.

## Complexity

Let `L` be source lines, `K` catalog skills, and `T` token characters. Extraction scans each catalog pattern over lines, roughly `O(K*T)` for this fixed pattern set. TF-IDF uses two documents with at most `K` unique technical tokens and sparse matrices. Comparing `J` jobs repeats this work `J` times (UI cap five). Database owner/time indexing accelerates history lookup; per-analysis skill/result queries are simple at demonstration scale. A larger system should batch history joins and paginate results.
