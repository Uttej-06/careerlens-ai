# Presentation and interview scripts

## Five-minute live demo

Prepare: open the verified public app, pre-load the model once, use only `data/sample_resumes/student.pdf`, and keep a second local browser window available. Do not show a private resume or recovery key on a projector. Use the real local or verified deployed address; do not invent a public URL.

| Time | Action and narration |
|---|---|
| 0:00–0:35 | Open Dashboard. “CareerLens helps students see what their resumes demonstrate for a specific role. These metrics come from the session; there are no invented placement statistics.” |
| 0:35–1:20 | Open Resume Analyzer, upload the synthetic PDF, extract, review the text, and analyze. Show tentative structured fields and skill list. “Extraction does not invent missing facts. Projects can satisfy the experience check.” |
| 1:20–2:20 | Open Job Matcher, extract the prefilled backend example, review required/preferred lists, choose Analyze with MiniLM and show the nearest source passages. Show missing REST API evidence and component weights. “The score is coverage and relevance, not hiring probability. Missing inputs are marked unavailable.” |
| 2:20–3:05 | Open source evidence and Skill Gap Analysis. Contrast a bare Testing mention with contextual Python/SQL evidence. “A missing mention is not proof the student lacks the skill.” |
| 3:05–3:45 | Open Learning Roadmap, switch 7/30 days, show practice tasks and a project extension. “These suggestions are generated from the current gaps; they do not claim any course was completed.” |
| 3:45–4:20 | Open Job Comparison, load four fictional jobs, compare. Explain top role using required/project coverage, and point out sparse requirements can affect ranking. |
| 4:20–4:50 | Return to Job Matcher, download/open PDF, save a summary, open History and delete it. “Raw resumes are not stored. Public history stays on this browser; Python history is separately key-scoped.” |
| 4:50–5:00 | Close with architecture and limitations: “Model inference is local to the visitor’s browser after the initial download, modular, tested, and inspectable. OCR, richer qualification handling, and durable cloud storage are future work.” |

Fallback: the public app needs initial downloads; if the venue has no network, the already-installed Python app can demonstrate its explicitly labeled baseline. If PDF extraction fails on a different file, explain the actual error and demonstrate the checked-in TXT sample; do not claim the failed file succeeded.

## Two-minute project introduction

“CareerLens AI is an explainable resume intelligence and placement preparation platform for engineering students. The problem is that students often apply to roles without knowing whether their resumes show the skills the job requests. A generic score does not tell them what to improve.

The application accepts PDF, DOCX, TXT, and pasted text. It extracts available facts, lets the student review them, and gives a rule-based completeness assessment. A student can then paste a job description, correct the extracted required and preferred skills, and inspect an evidence-based compatibility score.

The matching engine combines required and preferred skill coverage, MiniLM cosine similarity over sanitized descriptive passages, contextual project evidence, and degree-level relevance. Every component and effective weight is visible. Missing requirements are treated as unavailable. We do not describe the score as a probability of being hired or as a proprietary ATS result.

The output includes missing evidence, learning topics, practice tasks, 7-day and 30-day plans, and project suggestions. Students can compare several roles and export a PDF. Public summary history uses opt-in browser storage; raw resumes are not saved. The Python edition retains SQLite and recovery keys.

The public app separates document processing, a MiniLM inference worker, scoring, presentation, and browser storage. It needs no paid inference API. A complete Python/Streamlit edition is also retained. Tests cover parsing, score arithmetic, privacy boundaries, database operations, and the user journey. The remaining limitations include heuristic extraction, no OCR, limited qualification interpretation, and non-durable hosted SQLite. The aim is useful, transparent preparation support rather than automated hiring decisions.”

## One-minute algorithm explanation

“First, I extract explicit technical skills using a catalog of canonical names and aliases. I keep source lines so the user can inspect the evidence. I separate required and preferred job skills and allow correction.

Required coverage contributes 40 percent and preferred coverage 15 percent. Semantic similarity contributes 20 percent: a pretrained MiniLM model embeds short resume and job passages into 384-dimensional vectors. Cosine similarity retrieves the nearest resume passage for each job requirement, and their mean forms the semantic component. Names and demographic prose are excluded. Project evidence contributes 15 percent by checking whether target skills appear in action-based project statements. Degree-level relevance contributes the remaining 10 percent.

Each component lies between zero and one. I divide the weighted sum by the sum of available weights, then multiply by 100. For example, components .75, .5, .6, .5, and 1 produce 67 out of 100. If a job specifies no preferred skills, that component is excluded and weights are renormalized. This describes resume evidence under explicit rules; it is not hiring probability.”

## Likely placement officer questions

1. Can this guarantee shortlisting? — No. It supports preparation and evidence review, not employer decisions.
2. Is a student with no internship penalized? — The resume review accepts academic/personal projects; job-specific evidence is still required.
3. Can we rank an entire class? — Current scope is one resume and several jobs. Bulk consequential ranking requires validation and stronger privacy/fairness controls.
4. Can students manipulate scores? — Repetition is deduplicated, but false claims cannot be verified. Interview and project review remain essential.
5. Where do resumes go? — The public app processes them in browser memory. The Python edition uses server session memory. Both omit raw documents and contact fields from summaries.
6. Can a student see another student's records? — Public history is visible to users of the same browser profile, so delete it on a shared device. Python history uses owner recovery keys.
7. What should students do with a missing skill? — First check whether they know it but omitted evidence; otherwise use the suggested topics and exercises.
8. Are recommendations expensive? — Core features are local and require no paid API. Exercises do not require purchased courses.
9. Does it match our placement eligibility rules? — Only simple degree-level relevance is scored. CGPA cutoffs, discipline, backlogs, and employer policy require explicit future rules and human review.
10. What happens when hosting restarts? — Hosted SQLite is not guaranteed durable; exported reports are the dependable user-owned artifact.

## Likely software engineering interviewer questions

1. Why isolate business logic from Streamlit? — Deterministic tests and independent reuse; UI reruns do not define the algorithm.
2. Why keep both TF-IDF and embeddings? — The Python baseline is deterministic and inspectable; the public app integrates pretrained MiniLM for passage retrieval. Their scores are not interchangeable.
3. What prevents division by zero? — Empty targets produce unavailable components and active weights are validated before normalization.
4. How do you prevent SQL injection? — Parameterized queries, static SQL syntax, and database constraints.
5. How do you prevent cross-user history access? — Every read/delete includes an owner hash derived from a high-entropy recovery key.
6. What happens halfway through saving? — One SQLite transaction rolls back all inserted rows.
7. How do you test files without private data? — Generate documents from fictional fixtures and assert known text and skills.
8. What is your strongest regression test? — Exact score arithmetic plus counterfactual identity changes, history isolation, and full browser upload/report flow.
9. What would break at scale? — Native parsing resource costs, local SQLite concurrency/durability, unpaginated history, and lack of full identity/operations controls.
10. How would you validate NLP accuracy? — Create a labeled corpus, measure per-skill precision/recall and extraction error categories, and retain a held-out evaluation set.
11. Why not use all resume words in similarity? — Identity and nontechnical prose introduce irrelevant signals and potential proxies.
12. What does your test coverage number prove? — Statements executed by tests, not semantic accuracy, absence of defects, security certification, or fairness.
