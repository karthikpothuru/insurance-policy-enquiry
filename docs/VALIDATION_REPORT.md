# Phase 1A validation report

**Effective v1.1 classification: COMPLETE — TRAINING POC.** The revised mandatory gates passed. [Final release evidence](PHASE_1A_FINAL_RELEASE_REPORT.md)

**Historical closure classification under v1.0: CONDITIONAL COMPLETE.** The closure engagement passed the Windows offline gate, authorized Gemini/MiniLM evaluation, actual Streamlit browser and observed benchmark targets. Live Ollama and OpenAI checks remain blocked. No defensible global relevance cutoff was found. The report below retains the preceding implementation and smoke evidence. [Final closure report](PHASE_1A_FINAL_RELEASE_REPORT.md)

## Requirements and release scope

[AS-3 v1.0](https://karthik-pothuru.atlassian.net/browse/AS-3) was retrieved on 2026-12-10. The [local requirements snapshot](REQUIREMENTS.md) includes the supplied dataset amendment. The [traceability matrix](REQUIREMENTS_TRACEABILITY.md) expands the grouped acceptance criteria and records the dataset-driven changes. [Implementation progress](IMPLEMENTATION_PROGRESS.md) lists the 18 stages.

The application uses LangChain provider adapters, a shared service, a deterministic orchestrator, a verified in-memory repository and transactional SQLite summaries. The main source is in [src/insurance_poc](../src/insurance_poc). Implemented adapters cover Ollama, Gemini and OpenAI chat, Hugging Face and Ollama embeddings, and ChromaDB and FAISS cosine search.

## Stage 07 ingestion

SHA-256 before and after implementation is `b03122ef0b8c8ee753e1496c933d3715c1e8268077223f72261243025308e9fe`. All 15 columns were validated. The single embedding input per record is `policy_wording_summary`. The other 14 columns were stored and checked on readback. There were ten records in each of six populated policy types and all 60 were synthetic.

| Backend | Source | Validated | Embedded | Indexed | Failed | Dimensions | Total seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| ChromaDB | 60 | 60 | 60 | 60 | 0 | 256 | 1.314 |
| FAISS | 60 | 60 | 60 | 60 | 0 | 256 | 0.115 |

The standalone command used both actual backends and the deterministic offline `sha256-bag-of-words-v1` embedding. It verified every ID and the complete stored text and metadata, then released the temporary index. Repository tests verified duplicate rejection, rollback of partial ingestion, and no vector files in an isolated working directory. Startup invokes the same verified ingestion service. Streamlit tests verified reuse on rerun. [ChromaDB report](../evals/reports/ingestion-chroma.json) · [FAISS report](../evals/reports/ingestion-faiss.json)

## Dataset-driven acceptance

The positive exact-term search uses 40-year pure term with a minimum of INR 1 crore. The independently eligible records are `SSI-PURE-102` and `VCA-PURE-110`. Each has INR 2 crore coverage, so both remain after increasing the minimum to INR 2 crore. The exact 20-year pure-term request, money_back and personal_accident all returned no match. Both interfaces exercised comparisons, ordinal follow-ups, retrieval modifications and confirmed deletion. The 20-year, INR 2 crore health indemnity scenario returned `BSL-HEAL-103`.

## Automated tests and evaluation

- The post-fix offline Pytest run on Windows 11 with Python 3.13.7 had **76 passed and 6 live tests deselected**. The separate live run had **3 passed and 3 skipped**. FAISS emitted three SWIG deprecation warnings in each run. Offline source coverage was **91.40%** over 2,094 statements. Streamlit AppTest verified the adapter independently of line tracing. [Coverage JSON](../evals/reports/coverage.json)
- Ruff passed. The isolated suite exercised actual repositories, standalone ingestion, SQLite rollback, process-lifetime ownership, recovery, stale-write rejection and CLI/Streamlit parity. The Streamlit recovery test simulated a fresh browser after the inactivity lease expired and restored the last committed checkpoint.
- **64 golden scenarios, 128 of 128 executions passed.** After extending the exact-duration regression case, mean standard Recall@5 was 98.15% against an achievable ceiling of 98.15%. Precision@5 was 100%. The case with ten eligible records achieved its 50% ceiling. Tested privacy checks found zero PII leakage, raw transcript writes and unsupported claims. [Evaluation report](AI_EVALUATION_REPORT.md) · [Scenario results](../evals/reports/offline-evaluation.json)
- Human inspection and automated checks observed the supplied CSV as the only file under `data/` after verification. The local POC kept test and benchmark memory in temporary directories.

## Performance

Windows 11, Python 3.13.7, Intel64 Family 6 Model 165 Stepping 2. Fifteen iterations per backend, with 60 ordinary response samples and 15 summary-triggered response samples per backend. Measurements used the fixture LLM and embeddings.

| Metric | Target in ms | ChromaDB p95 in ms | FAISS p95 in ms |
|---|---:|---:|---:|
| Index ingestion | 5,000 | 489.419 | 28.337 |
| Semantic retrieval | 500 | 6.715 | 0.298 |
| Ordinary response | 4,000 | 2.676 | 1.153 |
| SQLite read | 100 | 0.259 | 0.258 |
| SQLite write | 200 | 3.399 | 2.834 |
| Response with summary | — | 5.633 | 6.143 |

The observed offline p95 values met the stated engineering targets. The live section records individual timings separately. Linux portability remains unmeasured. [Benchmark JSON](../evals/reports/benchmark.json)

## Live verification on 2026-12-10

The authorized run used `gemini-3.5-flash-lite`, selected from the Gemini API's available models, and the default `sentence-transformers/all-MiniLM-L6-v2` embedding model. The Hugging Face download fetched ten files from revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41` in 10.253 seconds. Gemini test calls used synthetic insurance evidence and application-generated signals.

| Check | Result |
|---|---|
| Gemini structured output | Passed the capability probe and a second structured generation through the application adapter. |
| Hugging Face embedding | Passed document and query encoding with 384 dimensions. |
| ChromaDB with real embeddings | Indexed and read back all 60 policies, with zero failures. Total ingestion took 1.895 seconds, including 0.818 seconds for embedding. |
| FAISS with real embeddings | Indexed and read back all 60 policies, with zero failures. Total ingestion took 0.931 seconds, including 0.880 seconds for embedding. |
| End-to-end via FAISS | Retrieved both expected 40-year policies, validated citation output, saved a SQLite summary and recovered it on restart. The exact 20-year follow-up returned no match after resume. |
| End-to-end via ChromaDB | Passed both policy IDs and UIN citations, SQLite save, restart, resume and the exact 20-year no-match regression. The inspected SQLite dump contained none of the test's synthetic identity markers. |
| Other live provider checks | Ollama chat, Ollama embeddings and OpenAI chat were skipped. They were outside the authorized model pairing and no test model was configured for those checks. |

The live ingestion timings exclude model initialization and download. The source fingerprint matches the Stage 07 fingerprint. [Live pytest results](../evals/reports/live-gemini-huggingface.xml) · [Live ChromaDB ingestion](../evals/reports/ingestion-live-huggingface-chroma.json) · [Live FAISS ingestion](../evals/reports/ingestion-live-huggingface-faiss.json)

The initial ChromaDB workflow exposed a parsing bug after memory resume. The parser treated the exact 20-year duration as a coverage amount and asked for clarification. The fix requires an amount to have coverage or currency context. The regression is exercised by a query unit test, a chained golden case and the live workflow. [Initial ChromaDB observation](../evals/reports/live-gemini-chroma-workflow-initial.json)

In the final instrumented ChromaDB workflow the matching turn took **2.966 seconds** and the no-match turn took **1.901 seconds**. Retrieval took 29.22 ms and 25.50 ms, respectively. The first startup took 14.178 seconds with the downloaded weights already cached, and restart took 2.722 seconds in the same Python process. SQLite reported a 0.28 ms summary read and writes of 5.34 ms and 8.56 ms. These are single-workflow observations. [Passing ChromaDB live workflow](../evals/reports/live-gemini-chroma-workflow.json)

## Operational commands and documents

Create the virtual environment and configure providers using the [README](../README.md). Use `python -m insurance_poc cli --offline` for a standalone local demo. With live settings configured, use `python -m insurance_poc cli` or `python -m insurance_poc web`. Change `VECTOR_STORE__PROVIDER`, `EMBEDDING__PROVIDER` or `LLM__PROVIDER` and applicable model settings, then restart.

- Design and data [HLD](HLD.md) · [LLD](LLD.md) · [Policy dictionary](DATA_DICTIONARY.md) · [Architecture decisions](ARCHITECTURE_DECISIONS.md)
- Operation [Configuration](CONFIGURATION_GUIDE.md) · [Providers](PROVIDER_INTEGRATION_GUIDE.md) · [Security and privacy](SECURITY_PRIVACY_GUIDE.md) · [User guide](USER_GUIDE.md)
- Development [Developer guide](DEVELOPER_GUIDE.md) · [Code walkthrough](CODE_WALKTHROUGH.md) · [Test plan](TEST_PLAN.md) · [AI evaluation guide](AI_EVALUATION_GUIDE.md) · [Changelog](../CHANGELOG.md)
- State and UI [Memory architecture](MEMORY_ARCHITECTURE.md) · [Memory dictionary](MEMORY_DATA_DICTIONARY.md) · [Frontend design](FRONTEND_DESIGN.md)

## Final closure checkpoint

Fresh verification recorded 103 offline passes, three live passes, three live skips, 91.68% source coverage, and 128/128 passing executions each in offline and model-backed golden modes. Eight uncached focused live repeats passed. Actual Edge browser acceptance and abrupt-restart recovery passed. All observed performance targets passed. Fresh MiniLM ingestion took 2.095 s for ChromaDB and 0.912 s for FAISS and indexed 60 records each. The source fingerprint remained unchanged. The expanded retrieval fixture reached 86.87% Recall@5 against its identical ceiling. No held-out threshold met the criteria. The shared ledger recorded 239 of 250 approved Gemini HTTP attempts.

[Closure release report](PHASE_1A_FINAL_RELEASE_REPORT.md) · [Performance](PERFORMANCE_BENCHMARK_REPORT.md) · [Calibration](RELEVANCE_CALIBRATION_REPORT.md) · [Provider evidence](LIVE_PROVIDER_VERIFICATION_REPORT.md)

## Final v1.1 verification

115 Windows offline tests and 42 Ubuntu WSL portability checks passed. Windows application coverage was 92.16% and Ruff passed. All 128 offline golden runs passed. Both real stores achieved 100% normalized and bounded standard Recall@5. The 29 held-out relevance scenarios passed on both backends. Five new Gemini attempts verified the changed exclusion path through the CLI. The ledger is 244/250. Browser, unchanged live and performance evidence was reused.

[Final results](PHASE_1A_FINAL_RELEASE_REPORT.md) · [Approved deferrals](LIVE_PROVIDER_VERIFICATION_REPORT.md) · [Held-out evidence](EVIDENCE_BASED_RELEVANCE_ASSURANCE_REPORT.md)
