# Phase 1A final release report

## A. Release summary

Previous classification **Conditional Complete**. Final classification **COMPLETE — TRAINING POC** under **Phase 1A v1.1**. The revised mandatory gates passed in the tested local, synthetic-data scope. There are no outstanding mandatory acceptance failures. [Approved amendment](PHASE_1A_REQUIREMENTS_AMENDMENT_V1_1.md)

## B. Approved decisions

- **D01** grades ceiling-normalized and bounded standard Recall@5 while continuing to report overall standard recall, its ceiling and precision.
- **D02** accepts the intentionally unset cutoff because independent held-out checks passed for filtering, evidence, refusal and grounding.
- **D03** requires the verified Gemini/MiniLM application workflow and defers live Ollama chat, OpenAI chat and Ollama embeddings. All adapters and offline contracts remain available.

The amendment includes a Jira-ready copy for separate user upload. AS-3 itself was unchanged.

## C. Real retrieval results

The original 18-query judgments were unchanged. Each store ran all 18 queries with real MiniLM embeddings and top-K of five. Each fixture has 11 positive queries, including 8 with one through five relevant documents and 3 with more than five. There were 3 valid no-match queries plus 4 zero-relevance rejection cases.

| Backend | Standard Recall@5 | Achievable ceiling | Ceiling-normalized Recall@5 | Bounded standard Recall@5 | Precision@5 | Metadata | Hard constraints | No-match | D01 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| ChromaDB | 86.87% | 86.87% | 100% | 100% | 100% | 100% | 100% | 100% | Passed |
| FAISS | 86.87% | 86.87% | 100% | 100% | 100% | 100% | 100% | 100% | Passed |

The table uses macro averages. The machine report includes query-level counts, values at K of one, three and five, and micro averages. Unsupported policy claims were zero in the applicable golden and held-out suites. [Retrieval evidence](../evals/reports/real-retrieval-v1.1.json)

## D. Evidence-based relevance

The 29 held-out scenarios passed on each backend with real embeddings and deterministic control assertions. All tested decisions, hard constraints, filters, no-matches, citations and numeric claims were correct. The held-out run recorded zero unsupported claims, tested PII leaks and forwarded injected instructions. A missing-search-constraint defect was corrected so an unknown or negated exclusion triggers clarification before retrieval. The revised branch passed targeted live Gemini CLI verification.

The earlier calibration found no defensible universal cutoff. `retrieval.relevance_threshold` is intentionally null. The held-out report records the fixture provenance and the correction of a mislabeled free-look case against the source CSV, with both the original receipt and the final result. [Relevance assurance](EVIDENCE_BASED_RELEVANCE_ASSURANCE_REPORT.md) · [Calibration](RELEVANCE_CALIBRATION_REPORT.md)

## E. Provider and application status

| Provider or capability | Implemented | Offline contract | Live status |
|---|---|---|---|
| Gemini `gemini-3.5-flash-lite` | Yes | Passed | Verified. Reused applicable live golden/smoke evidence and ran the changed CLI path. |
| Hugging Face `sentence-transformers/all-MiniLM-L6-v2` | Yes | Passed | Verified, 384 dimensions. |
| ChromaDB and FAISS | Yes | Both passed | Verified with both actual stores, fresh retrieval and existing Gemini application runs. |
| SQLite and working memory | Yes | Passed | Verified in actual browser and Gemini restart workflows. |
| CLI and Streamlit | Yes | Both passed | Live CLI regression passed; actual Edge browser evidence reused. |
| Ollama chat | Yes | Passed | DEFERRED_BY_APPROVED_REQUIREMENTS_AMENDMENT |
| OpenAI chat | Yes | Passed | DEFERRED_BY_APPROVED_REQUIREMENTS_AMENDMENT |
| Ollama embeddings | Yes | Passed | DEFERRED_BY_APPROVED_REQUIREMENTS_AMENDMENT |

Factory behavior and safe failure without silent provider substitution were verified with the offline configuration tests. [Provider matrix](LIVE_PROVIDER_VERIFICATION_REPORT.md)

## F. Regression and data integrity

- Windows offline suite **115 passed**, zero failures, six live cases deselected. Source coverage **92.16%**; Ruff passed.
- Ubuntu 24.04 WSL portability smoke **42 passed** across vector contracts, ingestion, SQLite, locking, CLI and Streamlit AppTest. Live model verification remains the separate Windows campaign.
- **128/128 offline golden executions passed** against 64 unchanged scenarios. Standard golden Recall@5 was 98.15%, and revised normalized and bounded golden recall were both 100%. The other applicable AI, memory and security gates passed.
- Existing live evidence includes **3 live smoke tests passed**, **128/128 live golden executions**, and **8/8 uncached live repeats**. One new targeted live CLI workflow with two exclusion cases passed. Three provider smoke cases are approved live deferrals. The targeted run recorded zero failures.
- The unchanged source SHA-256 is `b03122ef0b8c8ee753e1496c933d3715c1e8268077223f72261243025308e9fe`. The prior actual ingestion verified all 15 columns, all 60 policy records, wording-only embedding, 14 metadata fields and zero failures on each backend. No persistent vectors or raw transcripts were observed in the applicable tests.

[Windows pytest](../evals/reports/fc-pytest-offline-v1.1.xml) · [WSL pytest](../evals/reports/fc-pytest-linux-v1.1.xml) · [Coverage](../evals/reports/coverage-fc-v1.1.json) · [Golden evidence](AI_EVALUATION_REPORT.md) · [Dataset receipts](VALIDATION_REPORT.md)

## G. Evidence reuse and budget

Reused the earlier Gemini golden/repeat campaign, physical Edge journey with abrupt restart, and measured benchmark. The changed runtime branch validates explicit exclusions before a search. The prior browser exact-term and coverage searches, cited-policy exclusion follow-up, restart, and benchmark queries use the existing paths. New evidence covers that branch through both real backends in the held-out suite and live Gemini through the CLI. Evaluation reporting and configuration of the existing null cutoff do not change serving behavior.

The actual shared ledger increased from 239 to **244 of 250**. Five attempts were used, and **six authorized attempts remain**. [Targeted live receipt](../evals/reports/fc-live-exclusion-v1.1.json) · [Existing Edge journey](../evals/reports/closure-browser.json) · [Browser restart](../evals/reports/closure-browser-disconnect.json) · [Performance](PERFORMANCE_BENCHMARK_REPORT.md)

## H. Demonstration

Set the live provider variables in the demo guide, then run:

```powershell
.\.venv\Scripts\python.exe -m insurance_poc cli
.\.venv\Scripts\python.exe -m insurance_poc web
.\.venv\Scripts\python.exe -m insurance_poc cli --offline
```

The web interface uses configured providers at [http://127.0.0.1:8501](http://127.0.0.1:8501). The offline demo is available through the CLI. [Windows setup and guided journey](PHASE_1A_DEMO_GUIDE.md)

## I. Documents and current traceability

[Requirements](REQUIREMENTS.md) · [Amendment](PHASE_1A_REQUIREMENTS_AMENDMENT_V1_1.md) · [Traceability](REQUIREMENTS_TRACEABILITY.md) · [Closure plan](PHASE_1A_CLOSURE_PLAN.md) · [Progress](IMPLEMENTATION_PROGRESS.md) · [Evaluation guide](AI_EVALUATION_GUIDE.md) · [Validation report](VALIDATION_REPORT.md) · [README](../README.md) · [Changelog](../CHANGELOG.md)

## J. Scope and limits

Deferred providers retain their approved statuses. No global similarity cutoff was deployed, and the benchmark observations apply to this POC. Tested privacy and relevance results apply to the supplied synthetic data and tested attack indicators. Broader datasets or embedding models require new evidence. The dependency disclosure remains in the security assurance report. [Security evidence](SECURITY_ASSURANCE_REPORT.md)

## K. Recommendation

Close Phase 1A as **COMPLETE — TRAINING POC** under v1.1. Phase 1B may begin under a separately approved scope.
