# Viva preparation — 100 questions and answers

Counts: 30 basic, 30 intermediate, 20 advanced, 10 architecture/design, 10 limitations/future improvements. Answers describe the implemented system, not hypothetical features as if they already existed.

Edition scope: TF-IDF, Streamlit, SQLite, recovery-key, and AppTest answers refer to the Python edition. The public app uses pretrained MiniLM embeddings and browser-local summaries; see PUBLIC_EDITION.md. GitHub Pages does not execute Python.

## Basic questions (1–30)

1. **What is CareerLens AI?**
   A resume evidence review, job matching, and preparation planning application for students. It explains scores and recommends work based on gaps.

2. **What problem does it solve?**
   It helps students identify which job requirements their resumes communicate and what evidence or preparation to add next.

3. **Who are the target users?**
   Engineering students, internship seekers, job seekers, and placement officers demonstrating or reviewing preparation workflows.

4. **Why Python?**
   Python offers readable code and mature document processing, data analysis, machine learning utility, testing, and UI libraries.

5. **What does Streamlit provide?**
   Widgets, layouts, session state, charts, tables, file upload, and downloads in a Python application.

6. **What is NLP?**
   Natural language processing is computational analysis of human language. Here it includes normalization, section/skill extraction, and vector-based text comparison.

7. **Is this a trained AI model?**
   The public app uses a real pretrained MiniLM encoder for passage embeddings. This project did not pretrain it and it is not a hiring predictor. The Python baseline uses deterministic rules and TF-IDF.

8. **What file formats are supported?**
   Selectable-text PDF, DOCX, UTF-8 TXT, and manually pasted text.

9. **Which library reads PDF files?**
   PyMuPDF opens in-memory document bytes and extracts text from each page.

10. **Which library reads DOCX files?**
    python-docx reads paragraphs and tables after archive safety checks.

11. **What is a technical skill taxonomy?**
    A curated catalog of canonical skill names, aliases, categories, learning topics, and exercises.

12. **What is a skill alias?**
    An alternative explicit spelling, such as postgres for PostgreSQL or python3 for Python.

13. **What is required skill coverage?**
    The number of required skills positively mentioned in the resume divided by the number of required skills.

14. **What is preferred skill coverage?**
    The corresponding fraction for preferred requirements. It is unavailable if the preferred set is empty.

15. **What is TF-IDF?**
    A vector representation that multiplies term frequency by inverse document frequency, weighting terms according to their occurrence across documents.

16. **What is cosine similarity?**
    The dot product of two vectors divided by the product of their lengths. It measures directional similarity.

17. **What does a score of 80 mean?**
    It means 80 out of 100 under the configured evidence scoring rules. It is not an 80% probability of employment.

18. **What is an ATS-style assessment here?**
    A transparent completeness and text-structure heuristic. It does not reproduce any employer's proprietary ATS.

19. **Does missing evidence prove a missing skill?**
    No. The student might know it but omit it from the resume, or extraction may miss it.

20. **What is contextual evidence?**
    In this implementation, a skill appears in a project/experience line with an action verb and at least six words.

21. **Why is professional experience optional?**
    Students may demonstrate relevant work through academic or personal projects. The completeness check accepts projects or experience.

22. **What does the roadmap contain?**
    Daily skill priorities, topics, tasks, deliverables, and timeboxes for seven or thirty days.

23. **How many jobs can be compared?**
    The UI allows up to five job descriptions for one analyzed resume, with four synthetic examples available.

24. **What is SQLite?**
    An embedded relational database stored locally as a file and accessed through SQL.

25. **What is a primary key?**
    A field or group of fields that uniquely identifies a row. Analysis IDs and composite analysis-skill keys are examples.

26. **What is a foreign key?**
    A relationship constraint requiring a referenced record to exist, such as an analysis result referencing an analysis header.

27. **Are uploaded resumes stored permanently?**
    No. They stay in session memory. Explicit saving persists limited role/score/skill summaries only.

28. **How are reports generated?**
    ReportLab builds an in-memory PDF with escaped paragraphs, score tables, gap lists, and a roadmap.

29. **What does Pytest do?**
    It runs behavioral assertions against parsing, scoring, learning modules, reports, persistence, and UI workflows.

30. **Does the app require API keys?**
    No. The core works with local Python libraries after installation.

## Intermediate technical questions (31–60)

31. **How are Java and JavaScript kept separate?**
    Boundary-aware patterns reject substrings embedded in longer word tokens. C++, C#, and C have explicit punctuation-aware boundaries.

32. **How are duplicate skills handled?**
    Skills are canonicalized and deduplicated. Database composite keys also prohibit duplicate per-analysis skill associations.

33. **Why preserve source lines?**
    They let users inspect why a skill matched, detect extraction mistakes, and distinguish a bare mention from contextual evidence.

34. **How are preferred requirements identified?**
    Lines containing preferred, optional, bonus, or nice-to-have markers switch parser mode until a required marker appears. Ambiguous prose needs correction.

35. **What if a skill appears in both job lists?**
    Required takes precedence, so the skill is removed from the preferred set and is not counted in both coverage denominators.

36. **How are missing inputs handled?**
    Missing job targets produce `None` for the associated component. Remaining positive weights are normalized; no available component gives an unavailable total.

37. **What is the exact weighted formula?**
    `100 × Σ(w_i c_i) / Σ(w_i)` over available components with positive weights, rounded once to one decimal place.

38. **Why validate weights?**
    Negative, nonfinite, incomplete, or all-zero weights can create meaningless or undefined scores. The scoring helper rejects them.

39. **What is the difference between zero and unavailable?**
    Zero means a stated requirement has no matching evidence. Unavailable means the requirement or comparison basis is absent.

40. **What IDF formula is used?**
    Scikit-learn's smoothed default: `ln((1+n)/(1+df)) + 1`, followed by L2 normalization of TF-IDF vectors.

41. **How large is the TF-IDF corpus?**
    Two technical-token documents for each resume/job pair. It is a pairwise comparison, not a large trained corpus.

42. **Why deduplicate tokens before TF-IDF?**
    Repeating a skill should not improve evidence compatibility. The tradeoff is that term frequency no longer represents emphasis.

43. **Why not vectorize contact and demographic text?**
    It is irrelevant to the intended technical comparison and can introduce identity-related signals or proxies.

44. **How does project relevance work?**
    Count target skills appearing in qualifying action-based project lines, then divide by all required-or-preferred target skills.

45. **How is education scored?**
    Extracted degree levels are ordered diploma, bachelor, master, doctorate. The highest resume level is compared with the minimum stated alternative.

46. **Are degree subject and years of experience automatically scored?**
    No. They are presented for human review because the implemented rules do not reliably model their equivalence or nuance.

47. **How is completeness calculated?**
    Nine boolean checks contribute equally. The percentage is the fraction passed, with per-check improvement suggestions.

48. **How are weak bullets found?**
    The analyzer checks for action verbs, minimal context, excessive length, and verifiable outcome cues. It never invents accomplishments.

49. **How are repeated phrases detected?**
    Exact normalized duplicate bullet statements are counted. This is not a general paraphrase or plagiarism detector.

50. **Why limit uploaded file size?**
    It bounds ordinary resource use and rejects unexpectedly large inputs. It is one layer, not a complete denial-of-service defense.

51. **Why inspect expanded DOCX size?**
    DOCX is a ZIP archive. Small compressed inputs can expand dramatically, so the application checks total uncompressed size and entry count.

52. **How are parser errors shown?**
    Expected failures are converted into safe validation messages suggesting an unlocked, re-exported, or selectable-text document.

53. **What prevents SQL injection?**
    User values are bound as query parameters; they never form SQL syntax. The SQL-injection-like title test verifies literal storage.

54. **Why use transactions?**
    A save spans several tables. If any insertion fails, the transaction rolls back the entire partial analysis.

55. **What happens when an analysis is deleted?**
    Ownership is checked, dependent component/skill rows cascade away, and its role snapshot is removed in the same transaction.

56. **How are histories separated?**
    A random recovery key is hashed, and all list/delete queries include that owner hash. Different keys cannot retrieve each other's rows through the repository.

57. **How do you test documents without real resumes?**
    Create PDFs and DOCX files from fictional text, including multiple pages and tables, and assert expected extraction.

58. **What does AppTest verify?**
    Streamlit widget interactions and session transitions, including resume analysis, matching, comparison, history saving, and deletion.

59. **What does Playwright add?**
    A real browser exercises rendered widgets, actual upload/download, screenshots, navigation, and a narrow viewport.

60. **Why are scores across jobs only approximate ranking aids?**
    Different requirements, missing components, target counts, and pairwise IDF can change the scoring basis. A higher number does not guarantee the better career choice.

## Advanced questions (61–80)

61. **Is similarity independent of skill coverage?**
    No. Both use canonical skill sets, so signals overlap. Similarity adds inverse-frequency weighting and penalizes unmatched vocabulary, but weights need empirical validation.

62. **Could a resume with more irrelevant skills get lower similarity?**
    Yes. Additional unmatched tokens increase vector norm without increasing overlap. Required coverage may stay the same while cosine decreases.

63. **Is the total score monotonic when adding any skill?**
    No. Adding an irrelevant skill can decrease similarity. Adding relevant evidence generally helps its components, but the combined score must be analyzed under the precise inputs.

64. **How would you evaluate extraction quality scientifically?**
    Create independently labeled resumes/jobs, define annotation guidelines, measure precision/recall/F1 by skill and document type, and report error categories on held-out data.

65. **Why do passing tests not establish NLP accuracy?**
    Tests verify selected behavior on controlled cases. They do not estimate population performance without a representative labeled evaluation design.

66. **How would you evaluate job ranking?**
    Use human-labeled relevance judgments with agreement checks and ranking metrics such as NDCG, alongside qualitative errors and subgroup analysis.

67. **What is data leakage in a future trained system?**
    Evaluation information influences fitting or model selection, such as near-duplicate resumes across train/test splits. Split by candidate/source and protect a held-out set.

68. **Why not treat the score as calibrated probability?**
    There are no hiring-outcome labels, probabilistic model, or calibration procedure. Weighted evidence fractions have no validated probabilistic interpretation.

69. **How does the system address fairness?**
    The intended scoring schema excludes protected/contact/institution/grade inputs and includes counterfactual tests. Broader fairness requires evaluation beyond those design choices.

70. **Can technical proxies still produce bias?**
    Yes. Project opportunities and requested tools can correlate with access and background. Excluding demographics alone does not remove structural bias.

71. **Is hashing the recovery key equivalent to encrypting history?**
    No. Hashing avoids storing the raw capability, but summaries remain readable in SQLite. Hashes are not reversible encryption.

72. **Why is plain SHA-256 acceptable for this key but not passwords?**
    The key is generated with about 256 bits of entropy, making guessing infeasible under the design assumptions. Human passwords need a slow salted password hash because their entropy is much lower.

73. **What is the transaction isolation tradeoff in SQLite?**
    SQLite serializes writes and allows limited concurrent access depending on journal mode. Short transactions suit the demonstrator; write-heavy multi-instance usage needs another design.

74. **Does file validation fully sandbox native PDF parsing?**
    No. It bounds some inputs, but the native parser runs in the app process. Stronger isolation would use resource-limited worker processes and timeouts.

75. **How could uploaded text cause prompt injection here?**
    There is no LLM prompt execution path. Text is treated as input data, although it can still exploit extraction ambiguities or false claims; future LLM integration would need a separate threat model.

76. **How is report markup injection prevented?**
    User-derived text is XML-escaped before becoming ReportLab paragraphs. It is rendered as text rather than interpreted formatting commands.

77. **What does secure deletion guarantee?**
    SQLite secure-delete overwrites deleted content in affected database pages. It does not guarantee erasure of filesystem snapshots, backups, SSD remnants, or memory copies.

78. **How should algorithm versions be managed?**
    Persist a version with each result, document scoring changes, retain regression fixtures, and avoid comparing old/new scores as if their definitions were identical.

79. **What resource scaling issues remain?**
    Per-upload native parsing, per-session memory, finite catalog scans, unpaginated history, and SQLite storage/concurrency. Profiling should guide worker isolation, batching, and service boundaries.

80. **How would you improve uncertainty communication?**
    Report missing inputs, parser ambiguities, extraction confidence from validated data, and score sensitivity to weights. Do not attach invented statistical confidence intervals to deterministic rules.

## Architecture and design decisions (81–90)

81. **Why separate UI and business modules?**
    It keeps scoring testable without a browser and prevents widget reruns from becoming hidden business logic.

82. **Why use dictionaries instead of a large object hierarchy?**
    The small pipeline exchanges readable structured results. Typed models could improve larger APIs, but a complex inheritance hierarchy would add little value here.

83. **Why avoid an ORM?**
    Six tables and a narrow repository are manageable with parameterized sqlite3 queries. This reduces dependencies while preserving transactions and constraints.

84. **Why save immutable analysis snapshots?**
    An old result should preserve the inputs' interpretation and algorithm version. Changed requirements produce a new result rather than silently rewriting history.

85. **Why no traditional login page?**
    A visual login without real identity management would mislead users. A clearly explained recovery capability handles limited summary isolation for this scope.

86. **Why not permanently save resume text?**
    Most feedback can be used in-session, and history needs only summaries. Minimizing retention reduces unnecessary exposure and deletion complexity.

87. **Why are configurations centralized?**
    Upload limits, default weights, version, root path, and database path should be consistent across modules and tests.

88. **Why generate reports in memory?**
    It avoids sensitive temporary files and cleanup races. Download bytes are produced directly from the current analysis.

89. **Why Streamlit Community Cloud as the deployment target?**
    It is an optional Python-edition target. The public app uses GitHub Pages with browser MiniLM inference to avoid an always-running model server; hosting and device limits remain explicit.

90. **Why keep synthetic samples in Git?**
    They support reproducible tests and safe demonstrations. Real candidate files would create privacy risks and inconsistent expected results.

## Limitations and future improvements (91–100)

91. **What happens with a scanned PDF?**
    Without selectable text, extraction fails with an OCR/paste-text suggestion. OCR is not implemented.

92. **Does it understand every resume layout?**
    No. English heading rules, PDF reading order, and complex DOCX structures can fail. Users must review extracted text.

93. **Can negation detection fail?**
    Yes. Clause boundaries and phrases such as “not only” are difficult for short regex rules. A richer parser and labeled tests would improve it.

94. **Does it know every technology?**
    No. The curated catalog is finite. Unsupported skills need catalog additions and tests, not silent guesses.

95. **Can it verify a student's claimed project?**
    No. Repository inspection, demonstrations, interviews, or independent evidence would be needed, with the student's permission.

96. **Are the recommended learning plans guaranteed sufficient?**
    No. They are timeboxed starting points based on gaps. Prior knowledge, available time, and learning depth vary.

97. **Can the PDF display every language?**
    No. The current core font uses Latin coverage and replaces unsupported glyphs. Bundled licensed Unicode fonts would improve this.

98. **Is hosted SQLite durable?**
    It is not guaranteed durable on the deployment target. An external persistent database and operational controls are needed for dependable cloud history.

99. **What would you add before college-wide production use?**
    Consent and retention policy, durable storage, appropriate identity/access controls, parser isolation, rate limiting, accessibility testing, monitoring, and broader accuracy/fairness evaluation.

100. **What is the most important next research step?**
     Build a representative labeled evaluation set and measure extraction and ranking errors. Improvements should respond to observed failures rather than adding model complexity for appearance.
