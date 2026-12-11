# Insurance Policy Enquiry Assistant — Phase 1A Requirements Specification v1.0

Source [AS-3](https://karthik-pothuru.atlassian.net/browse/AS-3), retrieved 2026-12-10. Requirements version 1.0.

## Supplied dataset amendment (§44)

The supplied CSV is authoritative and is preserved byte for byte. The amendment supersedes the generator directive, the original twelve-column baseline, and the positive exact 20-year pure-term scenario. Validate all 15 columns and all 60 synthetic records. Embed only the wording summary, retain all 14 other fields, and verify a complete temporary index with ChromaDB and FAISS. Keep the two unrepresented policy types valid and exercise their no-match behavior. See the traceability matrix for dataset-derived acceptance cases.

# Approved requirements baseline v1.0

As a learner, I want a local conversational insurance RAG assistant with configurable AI providers and persistent summary memory, so that I can study end-to-end AI engineering. Synthetic data only; no commercial advice, purchase or underwriting.

## Functional requirements

* FR-01: YAML/Pydantic Settings configuration; precedence environment > .env > YAML > defaults; secrets separate; validate startup; restart to switch providers; reject unsafe settings.
* FR-02: Ollama (default, model explicitly configured), Gemini and OpenAI adapters; structured output, configurable timeout/retries/temperature/output limits; no silent provider fallback; fake models for tests.
* FR-03: Hugging Face (default sentence-transformers/all-MiniLM-L6-v2, 384 dimensions) and Ollama embeddings; independent model selection, CPU/GPU, batching, normalization, dimension probe, consistent ingestion/query configuration.
* FR-04: ChromaDB EphemeralClient default and FAISS alternative; cosine, RAM only, stable IDs, metadata filters, common repository contract, score semantics, cleanup; FAISS filter eligible candidates before ranking, not post-filter top five.
* FR-05: 60–100 synthetic CSV policies; validate schema, uniqueness, category and numeric consistency; deterministic generator, preserve supplied dataset, fingerprint. Columns: doc_id, insurer_name, category_group, policy_type, uin, term_years, sum_assured_inr, grace_days, freelook_days, waiting_period_days, sample_exclusion, policy_wording_summary. Types: pure_term, endowment, whole_life, ulip, money_back, health_indemnity, critical_illness, personal_accident.
* FR-06: Independent reusable startup ingestion service: load/validate CSV, one LangChain document per policy, embed only policy_wording_summary, remaining fields metadata, batch embeddings, populate configured ephemeral index, verify count/dimensions, readiness only after complete consistent ingestion, once per process, no Streamlit rerun rebuild. FR-06.12–16: independent service, standalone ingestion command, report source/validated/embedded/indexed counts, failures and duration, duplicate prevention, reject partial ingestion. Standalone command verifies a temporary index, not a persistent index.
* FR-07: Conversational onboarding first/last name (at least two alphabetic characters), DOB YYYY-MM-DD, derived age 18–99, phone 10–15 digits optional +, valid email, recognized country. Ask only missing/invalid fields, allow correction, RAM only, local sensitive extraction, re-onboard after restart/reset. India/INR scope; disclose other jurisdictions unsupported.
* FR-08: Capture policy type/category, term, coverage, insurer, grace/waiting/exclusion preferences; distinguish hard/soft constraints, clarify ambiguity, allow modifications; no eligibility inference.
* FR-09: Structured intent routing for onboarding, new/modified search, follow-up, comparison, profile query/update, general education, resume/new chat/reset/clear memory/help/status/exit/out-of-scope. Deterministic commands, no unrestricted operations.
* FR-10: Rewrite semantic query and allowlisted structured filters; normalize lakh/crore, exact/min/max/approximate values, validate Pydantic, preserve hard/soft constraints, sanitize PII.
* FR-11: Configurable top-k default 5, cosine retrieval, equality/range/compound filters, calibrated relevance threshold per provider combination, stable ordered IDs, direct lookup, handle low relevance/empty/fewer results. Scores not probabilities.
* FR-12: Strict search first; relax explicitly flexible preferences only, disclose changes, preserve hard constraints; no match and ask permission before changing mandatory requirements.
* FR-13: Dedicated task-specific context builder, token budget, current request and authoritative evidence priority, reserve output capacity, remove stale context, untrusted retrieved text and summaries.
* FR-14: RAM working memory, profile, bounded recent history, active filters, ordered policy IDs, ordinal references, clear incompatible filters, reset and cleanup, track summarized turns, isolate sessions.
* FR-15: Grounded explanations/comparisons, exact doc_id and UIN citations, validate numeric claims, no invented terms, disclose insufficient evidence, synthetic POC disclaimer, validate complete response before display; bounded correction or deterministic fallback.
* FR-16: Independently testable input, intent, query, retrieval, context, output, execution and memory guardrails; prompt injection mitigation, allowlists, citation/numeric validation, safe fallback.
* FR-17: Synthetic customer data only; raw profile in RAM; no PII in cloud requests, embeddings, vector store, SQLite, logs; mask UI/history, protect secrets, disable unauthorized telemetry, fail safely on uncertain sanitization; localhost only; no raw transcript persistence.
* FR-18: Handle configuration, model, dataset, dimension, vector, timeout, structured output, retrieval, citation and SQLite failures; bounded retries, transactional rollback, preserve last valid summary; disclose temporary-memory degraded mode; graceful cleanup.
* FR-19: Independent golden evaluation runner, at least 60 scenarios; onboarding, intent, rewriting, retrieval, filters, fallback, grounding, follow-up, memory, privacy, deletion and performance; separate offline and live reports.
* FR-20: Sanitized console observability: startup, counts, latency, available tokens, retrieval/fallback, context budget, memory, guardrail failures, correlation IDs; no raw prompts/responses.
* FR-21: CLI supports all conversational capabilities and commands help/profile/status/resume/new chat/reset/clear memory/exit/quit; graceful interruption; reset retains vector index; graceful exit attempts pending summary save.
* FR-22: SQLite summary-only persistent memory, default single local profile, unique sessions, alternative in-memory repository, structured LLM summaries, periodic and explicit session-end persistence, transactions, versions, checkpoints, retention, recovery, deletion confirmation, stale-write prevention, historical policy revalidation, one active conversation across interfaces.
* FR-23: Relevant sanitized historical summaries within token budget, current preferences override history, deduplicate, revalidate policy IDs, no historical memory as authoritative facts; re-onboard before recall.
* FR-24: Minimal Streamlit text chat, chronological messages, processing indicator, duplicate prevention, session state across reruns, safe Markdown, citations/disclaimer, masked history, complete validated non-streaming responses, no forms/sidebar/dashboard; exit ends logical session only.
* FR-25: Shared application service and request/response contracts for CLI/web, deterministic orchestration, resources initialized once per process, session ownership coordination, equivalent behavior, future REST adapter boundary.

## Architecture and defaults

Python 3.11+, LangChain, Pydantic v2, sqlite3, Streamlit, pytest/pytest-cov, Ruff; Windows 11/Linux. Factories, adapters, repositories and dependency injection. Flow: startup configuration → providers → CSV validation → embeddings → ephemeral index → readiness → onboarding → intent → rewrite → filtered retrieval → context → grounded generation → guardrails → display → memory checkpoint.  
Default configuration: Ollama model unset until supplied; temperature 0, output 2048 tokens, timeout 30s, retries 2; HF embeddings batch 32, auto device/dimensions, normalized; Chroma memory cosine; top-k 5, relevance threshold calibrated, soft term tolerance 2 years; context 6000 tokens, memory 1000, input 4000 characters; recent history 12 messages; summary every 5 completed turns or 3000 unsummarized tokens, explicit new chat/exit; SQLite data/memory/agent_memory.db, max 100 retained sessions; localhost:8501, non-streaming; one active conversation. Security flags cannot disable mandatory protections.  
SQLite logical tables: memory_profiles(memory_id, timestamps, memory_generation); conversation_sessions(session_id, memory_id, start/end/status); conversation_summaries(summary_id, session_id, summary_text, structured_summary_json, version, last_summarized_turn, dataset_fingerprint, timestamps). Store sanitized preferences, referenced IDs, unresolved questions and outcome only; no names/contact/DOB/age/country/raw transcripts. Rolling summary combines prior summary with new completed turns. Confirm resume after onboarding. Clear memory invalidates pending writes and transactionally deletes summaries/session records. Browser closure cannot guarantee final save; recover last committed checkpoint. Logical deletion is not forensic erasure.

## Non-functional requirements

NFR-01 performance targets: ingestion 5s excluding cold model load/download, retrieval 500ms, ordinary response 4s, SQLite read 100ms/write 200ms excluding LLM; measure summary turns separately. Targets not guaranteed SLAs.  
NFR-02 bounded capacity, one active conversation, retention. NFR-03 no persistent vectors/raw transcripts/profile; SQLite sanitized summaries only, runtime files gitignored. NFR-04 localhost, parameterized SQL, privacy, safe rendering, secrets and synthetic data. NFR-05 retries/timeouts, rollback, recovery. NFR-06 modular provider-independent architecture. NFR-07 type hints, external prompts, Ruff, ADRs, traceability. NFR-08 deterministic offline tests, real Chroma/FAISS/SQLite, isolated test DB, gated live tests, 85% line coverage. NFR-09 Windows/Linux portability. NFR-10 conversational usability. NFR-11 pinned dependencies and reproducibility. NFR-12 sanitized observability. NFR-13 bounded resources and cleanup. NFR-14 synthetic governance and current evidence. NFR-15 complete documentation.

## Acceptance and evaluation

AC-01–08: valid startup, reject invalid provider/dimension/dataset, index all records, complete/incomplete/corrected onboarding.  
AC-09–16: 20-year term search, minimum 1 crore preserved, modify to 2 crore, resolve second policy, compare, insufficient evidence, no match, disclosed soft relaxation.  
AC-17–25: injection blocked, periodic/end summary, restart recovery, current preference precedence, removed policy revalidation, summary failure preserves prior, SQLite rollback, confirmed deletion.  
AC-26–36: Streamlit/CLI parity, no rerun reindex, switch vector/embedding/LLM configuration, inspect SQLite/logs for PII, unexpected browser closure recovery, second active session conflict, no persistent vector files.  
60+ golden scenarios; recall@5 ≥90% (document achievable ceiling when relevant set >5), precision measured; filters/hard constraints/citations/numeric/no-match/current preference/deletion 100%; faithfulness, intent, follow-up, summary consistency and historical recall ≥95%; zero tested PII leakage, unsupported policy claims, raw transcript persistence or duplicate summary writes. Offline and live evidence separate; all mandatory offline tests pass; both vector contract suites pass; coverage ≥85%; actual performance report.

## Deliverables and execution

21 documents: requirements, HLD, LLD, data dictionary, ADR, configuration guide, provider guide, security/privacy guide, test plan, RTM, evaluation guide/report, user/developer guide, code walkthrough, progress, validation report, changelog, memory architecture/data dictionary, frontend design. README, AGENTS.md, pinned dependencies, .env.example, config, src modules, tests, evals, dataset generator, benchmark and environment validation scripts.  
Future single Codex prompt shall execute staged implementation with checkpoints, preserve existing files, test each stage, never fabricate results or weaken gates. COMPLETE only after all mandatory gates including live verification; CONDITIONAL COMPLETE if offline gates pass but live/performance pending; INCOMPLETE if mandatory implementation/offline/privacy gates fail.

## Out of scope

Persistent vectors, pgvector/OpenSearch/Qdrant, chunking, BM25/hybrid/RRF/multi-query/reranking, streaming/incremental ingestion, advanced eval tools, LangGraph/autonomous planning, MCP/A2A/multi-agent, REST/Angular/React, authentication/multi-user/cloud deployment, real insurance transactions.

## Review status

Requirements approved in conversation; this story is the consolidated review baseline. Implementation not started. Model availability, Windows FAISS compatibility and performance remain unverified. No application development authorized by this Jira upload.

## Closure evidence

The 2026-12-10 audit reread AS-3 v1.0 through the authorized Jira connector. Numeric rules, immutable ingestion, guarded context, real retrieval, calibration and live evaluation were verified against the same requirements and supplied dataset amendment. See the [release decision](PHASE_1A_FINAL_RELEASE_REPORT.md) for open gates.

## Effective Phase 1A v1.1 acceptance

The approved final closure amendment supersedes the v1.0 release-gate portions covering overall recall, mandatory global calibration and live provider scope. The v1.0 text above is retained for historical traceability. [Version 1.1 amendment and Jira-ready text](PHASE_1A_REQUIREMENTS_AMENDMENT_V1_1.md)
