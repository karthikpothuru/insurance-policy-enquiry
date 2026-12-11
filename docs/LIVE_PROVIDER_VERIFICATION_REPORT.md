# Live provider verification

| Capability | Verified model or implementation | Implementation status | Offline contract verification | Live verification | v1.1 applicability |
|---|---|---|---|---|---|
| Gemini LLM | gemini-3.5-flash-lite | Implemented and configurable | Passed factory and structured boundary | VERIFIED_USING_EXISTING_EVIDENCE for unchanged paths. Targeted live CLI exclusion regression VERIFIED. | Mandatory |
| Hugging Face embeddings | sentence-transformers/all-MiniLM-L6-v2 | Implemented and configurable | Passed normalization and provider boundary | VERIFIED with actual 384-dimensional encoding and both real stores. | Mandatory |
| ChromaDB | Ephemeral in-process cosine | Implemented and configurable | Passed repository contract, retrieval and ingestion | VERIFIED_USING_EXISTING_EVIDENCE for Gemini browser and performance. Targeted CLI and fresh retrieval also passed. | Mandatory |
| FAISS | In-memory normalized inner product | Implemented and configurable | Passed repository contract, retrieval and ingestion | VERIFIED_USING_EXISTING_EVIDENCE for the Gemini golden, workflow and performance paths. Fresh retrieval passed. | Mandatory |
| SQLite | Isolated and durable sanitized summaries | Implemented | Passed persistence, lock, recovery and deletion | VERIFIED_USING_EXISTING_EVIDENCE for browser, restart and deletion. | Mandatory |
| In-memory working state | Session state and in-memory adapter | Implemented | Passed lifecycle and isolation coverage | Working state exercised in verified live workflows. | Mandatory capability |
| Ollama LLM | Configurable Ollama model selection | Implemented and retained | Passed offline factory selection and configuration tests | DEFERRED_BY_APPROVED_REQUIREMENTS_AMENDMENT | Deferred live, offline required |
| OpenAI LLM | Configurable OpenAI model selection | Implemented and retained | Passed offline factory, credential validation and adapter tests | DEFERRED_BY_APPROVED_REQUIREMENTS_AMENDMENT | Deferred live, offline required |
| Ollama embeddings | Configurable Ollama embedding model selection | Implemented and retained | Passed offline factory, fake transport and embedding boundary tests | DEFERRED_BY_APPROVED_REQUIREMENTS_AMENDMENT | Deferred live, offline required |

The budget allowed 250 Gemini HTTP attempts. The full golden campaign used real Gemini responses and real embeddings, with identical validated requests replayed within the campaign. It passed 128 of 128 executions with no failed scenario, 89 Gemini requests and 434 replays. Reuse was only in memory. The focused repeats and performance suite exercise fresh requests to expose variation. The pricing and all billable call paths remained separate from the offline benchmark and from the historically reported smoke evidence.

PowerShell example for an explicitly authorized run, with a new ledger per approved campaign:

```powershell
$env:INSURANCE_GEMINI_LEDGER = Join-Path (Get-Location) '.uv-cache/new-approved-ledger.db'
$env:INSURANCE_GEMINI_CALL_LIMIT = '250'
$env:INSURANCE_ALLOW_CLOUD = '1'
$env:LLM__PROVIDER = 'gemini'
$env:LLM__MODEL = 'gemini-3.5-flash-lite'
$env:EMBEDDING__PROVIDER = 'huggingface'
$env:EMBEDDING__MODEL = 'sentence-transformers/all-MiniLM-L6-v2'
.\.venv\Scripts\python.exe scripts/live_closure.py --cutoff 175
```

The actual campaign consumed 239 of 250 attempts. For the Windows browser check, install `playwright==1.65.3` into the verification environment and use an installed Microsoft Edge executable. With the approved environment, run `python scripts/browser_closure.py` and `python scripts/browser_closure.py --disconnect`. The receipt records observed attempts across the shared ledger.

[Live golden evidence](../evals/reports/closure-live-golden.json) · [Fresh repeats](../evals/reports/closure-live-repeats.json) · [Live pytest](../evals/reports/closure-pytest-live.xml) · [Browser journey](../evals/reports/closure-browser.json) · [Browser disconnect](../evals/reports/closure-browser-disconnect.json) · [ChromaDB ingestion](../evals/reports/closure-ingestion-chroma.json) · [FAISS ingestion](../evals/reports/closure-ingestion-faiss.json)

## Final v1.1 targeted verification

The actual ledger was 239/250 before the new scope. The authorized CLI regression used 5 additional HTTP attempts and ended at 244/250, leaving 6. It verified onboarding, exit, known exclusion grounding and clarification without citations for an unverified exclusion. The 128-case live campaign and eight fresh repeats remain evidence for the unchanged pathways. Existing Edge and performance runs did not exercise the changed explicit exclusion search. The follow-up question about a cited policy's exclusions uses the unchanged follow-up path. [Targeted live CLI result](../evals/reports/fc-live-exclusion-v1.1.json) · [Approved deferrals](PHASE_1A_REQUIREMENTS_AMENDMENT_V1_1.md)
