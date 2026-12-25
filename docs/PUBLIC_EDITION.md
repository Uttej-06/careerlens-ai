# Public edition: real model without an inference API key

Owner: Uttej / `Uttej-06`.

## Hosting decision

GitHub Pages cannot execute Python, but can serve a browser application that runs a pretrained model on the visitor's device. This removes an always-on inference server bill and avoids transferring resume text to an API. The Python/Streamlit implementation is retained separately with its own SQLite and TF-IDF baseline.

| Option | Advantage | Tradeoff |
|---|---|---|
| Pages + browser MiniLM (selected) | Public portfolio hosting, private device inference, no inference key | Downloads/client resources; provider hosting limits |
| Streamlit Community Cloud + server model | Retains Python UI | Server memory/CPU/startup and storage limits; provider account setup |
| Free model API | Simple integration | Quotas, credentials, availability, resume transfer |
| Free shared CPU model hosting | Public server demo | Shared resources/sleep/startup behavior; separate account/setup |

No free service is promised unlimited. This architecture targets a portfolio demo, not a production recruitment service.

## Exact inference pipeline

- ID: `Xenova/all-MiniLM-L6-v2`.
- Verified fixed revision: `751bff37182d3f1213fa05d7196b954e230abad9`.
- Quantized weights: `onnx/model_quantized.onnx`, dtype `q8`.
- Runtime: Transformers.js 4.3.2, WebAssembly Web Worker, one WASM thread.
- Output: 384-dimensional mean-pooled, normalized sentence embeddings.
- License: Apache-2.0 per the model-host metadata.

The build downloads the fixed upstream files, verifies their Git blob hashes and the ONNX SHA-256, and includes them in the Pages artifact with their license/model card. Runtime files come from the locked ONNX Runtime package with its license/notices. Generated assets stay out of Git. The browser accesses only same-origin model/runtime paths; Hugging Face and jsDelivr are not inference-time dependencies. The runtime path includes its version and the model path includes its revision.

Model readiness includes a real embedding probe. Uploads immediately show the rule review and filename, then automatically run section retrieval. Idle, loading, loaded, and failed states are distinct; failures can retry in a fresh worker. Editing inputs invalidates old results, and direct job matching uses the latest text without requiring a separate extraction click.

The encoder retrieves related passages; it does not generate advice. Transparent rules/catalog entries supply checklist, gap topics, and exercises. It is not a hiring model trained on this project's data.

Documents are split into passages of up to 65 words. The model tokenizer's context window still applies; unusually token-dense passages may be truncated by the tokenizer. A maximum of 180 passages per input bounds resources; excess inputs are rejected. Batches of eight report progress. A four-minute timeout and explicit cancellation terminate the worker.

```text
best(j) = max_r cosine(embedding(job_passage_j), embedding(resume_passage_r))
semantic_component = mean_j(max(0, best(j)))
```

Every job passage has a displayed nearest resume passage, including weak matches. Nearest-neighbor existence is not proof of a requirement. Semantic similarity never manufactures an exact skill mention.

Six resume-only model questions retrieve passages about skills, projects, experience, outcomes, certifications/application, and responsibilities. Results are source text for human review, not quality scores or invented accomplishments.

## Scoring and state

Default weights: required 40%, preferred 15%, semantic 20%, projects 15%, degree 10%. Unavailable components are excluded and remaining weights normalized. Rules-only mode explicitly omits semantic similarity. Inference errors are visible and never silently replaced with a fake model result.

PDF.js processes selectable PDF text, Mammoth extracts raw DOCX text, TXT uses UTF-8. UI text is escaped, reports render strings, CSV formula-like cells are prefixed. Upload/page/archive/text limits reduce common abuse but do not constitute complete sandboxing or security certification.

Raw inputs/embeddings stay in page/worker memory. Model files can stay in browser cache. Opt-in localStorage keeps at most 50 summaries with no raw resume, source passages, emails, or phones. Role titles are user text; the UI warns against putting personal details in them. Shared-browser users can read local summaries.

App/model/font hosting providers receive ordinary network metadata. No resume inference API call is made. Clearing session state is not a guarantee of immediate physical memory erasure.

## Deployment and verification

Pages CI builds under Node 24, tests the public engine, prepares verified model/runtime assets, and deploys static output. Model weights are not committed; build-time downloads use the upstream host, while visitors download from Pages. The actual public URL must pass `scripts/public_browser_check.py` and `scripts/public_regression_check.py`; HTTP 200 or a green build alone does not establish inference success.

Primary references:

```text
https://huggingface.co/Xenova/all-MiniLM-L6-v2
https://huggingface.co/docs/transformers.js
https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits
https://docs.streamlit.io/deploy/streamlit-community-cloud
```
