# Phase 1A v1.1 final closure amendment

This user-approved workspace amendment applies to the Insurance Policy Enquiry Assistant educational and demonstration POC. The source baseline is [AS-3 Phase 1A v1.0](https://karthik-pothuru.atlassian.net/browse/AS-3), including the immutable synthetic dataset amendment. The local v1.0 requirements and previous validation results remain historical evidence. The amendment is ready for the user to upload to Jira separately.

| Decision | Prior gate | Effective v1.1 gate | Affected requirements |
|---|---|---|---|
| D01 | Standard Recall@5 ≥90% across all positive cases | Ceiling-Normalized Recall@5 ≥90% and standard Recall@5 ≥90% for queries with 1–5 relevant documents. Report standard Recall@5 across all positive queries and its achievable ceiling. Report Precision@5. Maintain 100% metadata filter correctness, hard constraints and no-match correctness, and zero unsupported policy claims. | FR-11, FR-19, NFR-08, AC-09–16, evaluation and release gates |
| D02 | Successful global relevance threshold calibration | A null global threshold is accepted only when held-out evidence demonstrates safe intent routing, validated metadata, hard constraints, controlled fallback, evidence, citations, numeric facts, no-match and out-of-scope behavior. Preserve the configurable threshold. | FR-08–16, FR-19 and retrieval/relevance release gates |
| D03 | Live verification across all implemented providers | Require Gemini with the existing model, Hugging Face MiniLM, ChromaDB, FAISS, SQLite, CLI and Streamlit. Keep all provider adapters, factories, configuration and offline contracts. Defer other live calls. | FR-02–04, FR-22, FR-24–25, NFR-08, AC-26–30 and provider release gates |

## Provider deferrals

Ollama LLM, OpenAI LLM, and Ollama embeddings each have live status **DEFERRED_BY_APPROVED_REQUIREMENTS_AMENDMENT**. Their implementations and applicable offline tests remain mandatory. Live Gemini uses the previously verified `gemini-3.5-flash-lite`. Live embeddings use `sentence-transformers/all-MiniLM-L6-v2` with actual 384-dimensional vectors.

## Revised Definition of Done

Classify the release **COMPLETE — TRAINING POC** when the revised retrieval and relevance gates pass, mandatory runtime paths and providers are verified, and all unchanged mandatory gates pass. These include the unchanged CSV, complete in-memory ingestion, policy evidence and grounded output, session isolation, SQLite persistence and recovery, confirmed deletion, privacy and security, current offline regression and golden results, at least 85% source coverage, Ruff, applicable live/browser and performance evidence, traceability, and demonstration documentation. Production readiness and Phase 1B features are outside this amendment.

## Jira-ready amendment text

> Phase 1A v1.1 final closure amendment for AS-3. Preserve the supplied synthetic dataset and all existing mandatory functionality. For retrieval, require ≥90% ceiling-normalized Recall@5 and ≥90% standard Recall@5 on queries with one to five relevant records. Continue reporting standard Recall@5 across all positive queries, its maximum achievable ceiling, and Precision@5. Keep hard constraints, metadata and no-match correctness at 100%, with zero unsupported policy claims. Accept an unset global similarity threshold when independent held-out evidence verifies alternative relevance controls. Require live Gemini, MiniLM, ChromaDB, FAISS, SQLite, CLI and Streamlit. Defer live Ollama chat, OpenAI chat and Ollama embedding checks while preserving adapters, configuration and offline verification. All other Phase 1A gates remain in force. The target classification is COMPLETE — TRAINING POC.
