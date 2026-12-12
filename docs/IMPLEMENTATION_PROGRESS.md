# Implementation progress

| Stage | Objective and requirements | Files and evidence | Status | Next |
|---|---|---|---|---|
| 01 | Inspect workspace and retrieve AS-3 v1.0 | REQUIREMENTS.md. Jira description retrieved. The initial worktree contained only the supplied CSV and Git metadata. PowerShell inspected the header and distribution and computed SHA-256 `b03122ef0b8c8ee753e1496c933d3715c1e8268077223f72261243025308e9fe`. | Complete | 02 |
| 02 | Architecture foundation and dependency baseline | Created settings, package layout and ADR. uv installed pinned runtime providers under Python 3.13 on Windows. | Foundation implemented | 03 |
| 03 | Typed configuration and mandatory safety settings | config.py and config/application.yaml. Ingestion instantiated validated settings for both providers. | Implemented, isolated precedence tests pending | 04 |
| 04 | LangChain LLM contract, adapters and offline implementation | Inspected installed Ollama, Gemini and OpenAI model fields and structured output capability. Live calls gated. | Implemented, live checks pending | 05 |
| 05 | Embedding providers and consistent dimensions | Inspected installed SentenceTransformer/Ollama embedding signatures. Offline embedding and shape probe exercised by both ingestion runs. | Implemented, live checks pending | 06 |
| 06 | Chroma and FAISS repositories | Both real backends initialized and stored 60 policies. Repository contract suite follows. | Implemented, contracts pending | 07 |
| 07 | Supplied dataset, independent reusable ingestion and verification | evals/reports/ingestion-chroma.json and ingestion-faiss.json. Both indexed 60 of 60 with zero failed records, verified content and metadata, and returned the existing index on a second call. The embedding fixture was offline. | Both backend runs passed, command tests pending | 08 |
| 08 | Local onboarding, validation and corrections (FR-07) | customer.py and onboarding cases. Eight golden onboarding scenarios passed on both backends. | Verified offline | 09 |
| 09 | Intent, rewriting and INR normalization (FR-08–10) | conversation.py, requirements.py, orchestrator.py. Fixed an exact-coverage prefix bug exposed by the first full golden run. Final intent and hard-constraint metrics passed. | Verified offline | 10 |
| 10 | Filtered retrieval and fallback (FR-11–12) | retrieval.py, repository contracts and retrieval/fallback cases. Confirmed exact 20 years, money_back and personal_accident are no-match. | Verified offline, live calibration pending | 11 |
| 11 | Grounded responses and context budget (FR-13–15) | grounding.py and orchestrator.py. Citation and numeric assertions passed, including deliberately corrupted model output. | Verified offline | 12 |
| 12 | SQLite memory and resume (FR-14, FR-22–23) | memory.py and application_service.py. Rollback, checkpoints, retention, interruption, stale writes and process ownership passed. | Verified offline | 13 |
| 13 | Privacy and guardrails (FR-16–18) | guardrails.py and provider boundaries. Golden tests observed zero tested PII leakage, unsupported claims and persisted raw transcripts. | Verified offline | 14 |
| 14 | Shared service and CLI (FR-21, FR-25) | application_service.py, ui/cli.py and CLI commands. Standalone offline CLI journey and pytest adapter journey passed. | Verified offline | 15 |
| 15 | Streamlit and rerun behavior (FR-24–25) | ui/streamlit_app.py. Streamlit AppTest journey and reconnect passed and the repository object was reused across reruns. | Verified offline | 16 |
| 16 | Observability and benchmark (FR-20, NFR-01) | Logging, benchmark.py and benchmark.json. All observed offline p95 latency targets met on Windows. | Verified offline, live performance pending | 17 |
| 17 | Tests and evaluation (FR-19, NFR-08) | 75 passed, six live skips, 91.40% source line coverage. 64 golden scenarios and 128/128 passing executions, with 98.08% mean Recall@5. Ruff passed. | Offline gates passed | 18 |
| 18 | Documentation, traceability and release check (NFR-15) | 21 formal documents, README, AGENTS.md, both standalone ingestion reports, benchmark, evaluation and validation reports. Source CSV hash rechecked. | Conditional complete | Authorized live verification remains pending |

Final package compatibility check passed. Both independent ingestion entry points indexed 60 of 60 records, with zero failed records, and closed their in-memory stores.

## Live verification follow-up · 2026-12-10

- Ran Gemini `gemini-3.5-flash-lite` and downloaded the default Hugging Face `all-MiniLM-L6-v2` weights with user authorization. The model produced 384-dimensional embeddings. ChromaDB and FAISS each verified all 60 records with zero failures.
- Fixed a query parser bug found in the live restart sequence. The parser now requires coverage-specific context before interpreting a numeric qualifier as a coverage amount. A unit test, a chained golden case and the live restart smoke exercise the exact 20-year request after resuming a 40-year search.
- Final checks recorded 3 live tests passed and 3 outside-scope provider tests skipped. The additional instrumented ChromaDB workflow passed. The offline suite recorded 76 passed, 91.40% coverage, 128 of 128 golden executions and a clean Ruff check. The CSV fingerprint was unchanged.
- Release remains Conditional Complete. Broader live evaluation, relevance calibration, repeated live performance samples and the other provider smoke checks remain pending. See the [validation report](VALIDATION_REPORT.md) for observed timings and artifacts.

## Phase 1A closure engagement

Start 2026-12-10T19:17:12+05:30.

| Stage | Objective and evidence | Status |
|---|---|---|
| 01 | Workspace inventory, AS-3 read-only retrieval, source fingerprint and 81-row closure plan. | PASSED |
| 02 | Source SHA-256 and real MiniLM ingestion in both stores, 60/60 and zero failures | PASSED |
| 03 | 18 independent retrieval judgments per backend. Precision, constraints and no-match passed; standard R@5 86.87% at its ceiling. | PASSED |
| 04 | 201 candidates per backend. Held-out recall 50% and false acceptance 35.74% at diagnostic cutoff, none accepted. | FAILED |
| 05 | 128/128 real-provider golden executions with identical-request replay; 8/8 fresh focused repeats. Reports under evals/reports. | PASSED |
| 06 | Typed numerical corrections and 27 new closure regressions exercised alongside existing unit and golden checks. | PASSED |
| 07 | Gemini and MiniLM verified, real FAISS and Chroma passed; Ollama disabled/unavailable and OpenAI credential missing. | BLOCKED |
| 08 | Preserved hard constraints before optional context and rejected unsafe history. Regression tests passed. | PASSED |
| 09 | SQLite write lock, checkpoints, deletion, real active-tab closure and abrupt restart covered. | PASSED |
| 10 | Actual installed Edge loopback journey, concurrent client protection, explicit exit/restart and active-tab disconnect verified. | PASSED |
| 11 | Audit findings reduced from 57 records to 5 Chroma server records. App uses in-process Chroma and synthetic identity throughout. | PASSED |
| 12 | Repeated measurements completed for both modes and backends. All observed targets passed. | PASSED |
| 13 | Patched numeric, context and dependency findings. Request reuse limited to identical evaluation calls; application retains original architecture. | PASSED |
| 14 | Ruff, compileall, package checks and offline/full eligible live tests. 106 passed, 3 skipped, coverage 91.68%. | PASSED |
| 15 | Golden application gates passed. Expanded retrieval below 90% at the fixed top-five ceiling. | FAILED |
| 16 | Updated Phase 1A documentation and created six closure deliverables. | PASSED |
| 17 | Audited all 81 AS-3 IDs and updated dataset and release gate statuses. | PASSED |
| 18 | Conditional Complete. Required alternative providers and relevance/expanded-recall gates remain open. | BLOCKED |

Closure checkpoint 2026-12-10T19:33:26+05:30. Individual run durations and artifact timestamps are retained in the verification outputs. Stage start times were not instrumented separately.

[Final report](PHASE_1A_FINAL_RELEASE_REPORT.md) · [Calibration](RELEVANCE_CALIBRATION_REPORT.md) · [Benchmark](PERFORMANCE_BENCHMARK_REPORT.md)

## Final closure against Phase 1A v1.1

Opened 2026-12-10T22:04:01+05:30.

- [x] FC-01 Audited baseline artifacts, actual Gemini ledger (239/250), immutable dataset hash, provider coverage and affected runtime paths. Existing live/browser/benchmark evidence remains applicable to unchanged paths.
- [x] FC-02 Recorded the user-approved amendment and a Jira-ready section in PHASE_1A_REQUIREMENTS_AMENDMENT_V1_1.md.
- [x] FC-03 Real MiniLM D01 rerun on both stores passed. Standard and ceiling 86.87%, normalized and bounded 100%. Added 11 metric cases.
- [x] FC-04 29 independent scenarios passed per store. Resolved an unverified exclusion control and corrected the independent R08 label from the CSV. Kept the threshold null.
- [x] FC-05 Mandatory Gemini/MiniLM, both repositories, memory and interfaces verified. Deferred alternative live providers retained under D03.
- [x] FC-06 115 Windows offline tests, 42 Ubuntu WSL smoke tests, 128 offline golden executions; 92.16% coverage, Ruff passed. Live CLI regression passed with five additional calls.
- [x] FC-07 Updated the effective requirements, traceability, validation, evidence and demonstration documentation.
- [x] FC-08 All revised gates passed. COMPLETE — TRAINING POC.

Closed 2026-12-10T22:21:44+05:30. Ledger 244/250. The immutable CSV retained its SHA-256.

[Final evidence](PHASE_1A_FINAL_RELEASE_REPORT.md)

## Antigravity comparison · 2026-12-12

Reviewed the separate AS-3 implementation in `C:\AntiGratvity workspace\insurance policy enquiry`. Adapted direct UIN lookup and inclusive day bounds using the existing AS-3 application and repository interfaces. UIN lookup reuses document-ID readback and skips query embedding. Grace, waiting, and free-look operators are parsed per field so a coverage qualifier cannot change a day constraint. The approved CSV has the same parsed rows as the Antigravity copy and a different byte fingerprint. The approved file remained unchanged.

The complete offline suite passed with 118 tests and 6 live cases deselected. It includes focused ChromaDB and FAISS checks and the 128 offline golden executions. Ruff passed.
