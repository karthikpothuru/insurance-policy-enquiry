# Requirements traceability

Source AS-3 v1.0, retrieved 2026-12-10, and the controlling dataset amendment (§44). Jira supplies grouped ranges for acceptance criteria. The rows below expand each range using the master prompt's individual behaviors. See [validation](VALIDATION_REPORT.md) and [evaluation results](AI_EVALUATION_REPORT.md).

## Functional requirements

| ID | Requirement | Source | Module and symbol | Test or command | Evidence or scenario | Actual result | Status | Limitation |
|---|---|---|---|---|---|---|---|---|
| FR-01 | Configuration precedence, safety and switching | AS-3 | config.Settings | test_settings_precedence_and_secret_exclusion | intent-02 | Passed in fresh offline verification | VERIFIED | — |
| FR-02 | Ollama, Gemini and OpenAI chat | AS-3 | providers.llm.create_llm | test_real_adapter_construction_is_configuration_only | Gemini live golden and current targeted CLI; offline factory tests | Mandatory Gemini verified. Other live providers deferred separately. | VERIFIED | See D03 provider deferrals. |
| FR-03 | Hugging Face and Ollama embeddings | AS-3 | providers.embeddings.create_embedding | test_embedding_factory_and_matrix_validation | Fresh real MiniLM retrieval and actual ingestion receipts | Mandatory MiniLM encoding passed with 384 dimensions. | VERIFIED | See D03 provider deferrals. |
| FR-04 | Ephemeral Chroma and FAISS | AS-3 | providers.vector_store.create_repository | test_empty_filter_score_and_contract | Both backend reports | Passed in fresh offline verification | VERIFIED | — |
| FR-05 | Supplied synthetic CSV validation | AS-3 | rag.dataset.transform | test_rejects_invalid_field | Stage 07 SHA-256 | Passed in fresh offline verification | VERIFIED | — |
| FR-06 | Independent startup ingestion | AS-3 | rag.ingestion.Ingestion.run | test_60_verified_once_exact_metadata_and_only_summary_embedded | Both backend reports | Passed in fresh offline verification | VERIFIED | — |
| FR-07 | Local conversational onboarding | AS-3 | customer.update_profile | test_onboarding_local_natural_language | onboarding-01–08 | Passed in fresh offline verification | VERIFIED | — |
| FR-08 | Search requirements and modifications | AS-3 | rag.requirements.extract_requirements | test_lakh_crore_numeric_range_and_category_change | Numeric and follow-up regression tests | Units, exclusions, ambiguity and history passed | VERIFIED | Ambiguous requests require clarification. |
| FR-09 | Structured intent and deterministic command routing | AS-3 | conversation.local_intent, orchestrator.Orchestrator._classify | test_cli_complete_journey_and_idempotent_cleanup | intent-01–06 | Passed in fresh offline verification | VERIFIED | — |
| FR-10 | Allowlisted query rewriting and INR normalization | AS-3 | rag.requirements.SearchRequirements, providers.vector_store.Filter | test_query_allowlist | Numeric regression, golden and real retrieval | Typed filters and canonical rewriting passed | VERIFIED | Controlled vocabulary and typed constraints. |
| FR-11 | Cosine retrieval, policy lookup and relevance | AS-3 | rag.retrieval.Retriever.search | test_provider_failures_and_fallback_keep_hard_constraints | real-retrieval-v1.1.json; evidence-based-relevance-v1.1.json | D01 and D02 passed on both backends. | VERIFIED | Overall standard recall 86.87% at its ceiling. Threshold intentionally null. |
| FR-12 | Controlled fallback and no-match | AS-3 | rag.retrieval.Retriever.search | test_provider_failures_and_fallback_keep_hard_constraints | fallback-01–06 | Passed in fresh offline verification | VERIFIED | — |
| FR-13 | Bounded evidence and context | AS-3 | rag.grounding.build_context | test_budget_and_grounding_validation | Context overflow, malicious evidence and historical input regressions | Mandatory constraints preserved | VERIFIED | UTF-8 byte estimate, not provider tokenization. |
| FR-14 | Working memory and displayed order | AS-3 | conversation.Session, references | test_streamlit_same_business_journey_and_no_duplicate_rerun | followup-01–06 | Passed in fresh offline verification | VERIFIED | — |
| FR-15 | Grounded facts, citations and numeric validation | AS-3 | rag.grounding.validate_grounded, render_facts | test_invalid_model_facts_are_replaced_by_authoritative_facts | grounding-01–06 | Passed in fresh offline verification | VERIFIED | — |
| FR-16 | Input, query, retrieval, context, output and execution guardrails | AS-3 | orchestrator.Orchestrator, providers.vector_store.Filter | test_query_allowlist | Held-out relevance suite and targeted live CLI | Unsafe exclusion constraints clarify before retrieval. | VERIFIED | Applies to documented tested inputs. |
| FR-17 | Local identity and privacy | AS-3 | customer.update_profile, providers.llm.LangChainLLM._invoke | test_recovery_after_reopen_and_new_requirements_override | privacy-01–06 | Passed in fresh offline verification | VERIFIED | — |
| FR-18 | Recoverable failures and safe cleanup | AS-3 | rag.ingestion.Ingestion._build, memory.SQLiteMemory._write | test_summary_failure_preserves_checkpoint_and_warns | SQLite rollback and partial-index tests | Passed in fresh offline verification | VERIFIED | — |
| FR-19 | Independent golden evaluation | AS-3 | evaluation.evaluate | test_evaluate_against_all_independent_golden_cases | 128 offline and 128 reused live golden executions; 8 live repeats | Applicable AI gates passed. | VERIFIED | Original fixture unchanged. Full live campaign reused under v1.1. |
| FR-20 | Sanitized observability | AS-3 | bootstrap.configure_logging, application_service.ApplicationService.process_message | test_recovery_after_reopen_and_new_requirements_override | privacy-01–06 | Passed in fresh offline verification | VERIFIED | — |
| FR-21 | CLI commands and lifecycle | AS-3 | ui.cli.chat | test_cli_complete_journey_and_idempotent_cleanup | CLI journey | Passed in fresh offline verification | VERIFIED | — |
| FR-22 | SQLite memory, retention and deletion | AS-3 | memory.SQLiteMemory, ProfileLock | test_sqlite_atomic_rollback_prior_summary_and_stale_write | Existing live Gemini browser and SQLite recovery evidence | Physical restart, recovery and deletion passed. | VERIFIED_USING_EXISTING_EVIDENCE | Fresh offline isolation and deletion also passed. |
| FR-23 | Memory relevance and current precedence | AS-3 | application_service.ApplicationService._accept_history | test_removed_policy_reference_is_revalidated | memory-01–05 | Passed in fresh offline verification | VERIFIED | — |
| FR-24 | Streamlit text chat and reruns | AS-3 | ui.streamlit_app.render | test_streamlit_same_business_journey_and_no_duplicate_rerun | Existing actual Edge acceptance and abrupt restart | Actual loopback UI path and competing session controls passed. | VERIFIED_USING_EXISTING_EVIDENCE | Fresh AppTest also passed. |
| FR-25 | Shared service and request contract | AS-3 | application_service.ApplicationService, Message | test_streamlit_same_business_journey_and_no_duplicate_rerun | CLI and Streamlit parity | Passed in fresh offline verification | VERIFIED | — |
| FR-06.12 | Reusable independent ingestion | AS-3 | rag.ingestion.Ingestion.run | test_60_verified_once_exact_metadata_and_only_summary_embedded | Stage 07 | Passed in fresh offline verification | VERIFIED | — |
| FR-06.13 | Standalone ingestion command | AS-3 | __main__.ingest | test_independent_command_reports | Both command runs | Passed in fresh offline verification | VERIFIED | — |
| FR-06.14 | Counts, durations, dimensions and readiness report | AS-3 | rag.ingestion.IngestionReport.write | test_independent_command_reports | Both backend reports | Passed in fresh offline verification | VERIFIED | — |
| FR-06.15 | Duplicate prevention | AS-3 | rag.ingestion.Ingestion.run, providers.vector_store.CosineRepository._validated | test_vector_write_rejects_duplicates_and_wrong_dimension | Repeat run returned same repository | Passed in fresh offline verification | VERIFIED | — |
| FR-06.16 | Partial-ingestion rejection | AS-3 | rag.ingestion.Ingestion._build | test_invalid_dimension_and_partial_embedding_batch | test_partial_index_is_closed_and_unpublished | Passed in fresh offline verification | VERIFIED | — |

## Non-functional requirements

| ID | Requirement | Source | Module and symbol | Test or command | Evidence or scenario | Actual result | Status | Limitation |
|---|---|---|---|---|---|---|---|---|
| NFR-01 | Performance targets | AS-3 | benchmark.benchmark | test_benchmark_command_uses_isolated_memory | Existing repeated performance benchmark | All observed targets passed. | VERIFIED_USING_EXISTING_EVIDENCE | Eight ordinary live samples per backend. No live ordinary-turn p95. |
| NFR-02 | Capacity, retention and ownership | AS-3 | memory.SQLiteMemory._prune, ProfileLock | test_sqlite_schema_retention_interruption_validation | Memory integration | Passed in fresh offline verification | VERIFIED | — |
| NFR-03 | Ephemeral vectors and sanitized summaries | AS-3 | providers.vector_store, memory.Summary | test_empty_filter_score_and_contract | Actual backends and clean test directory | Passed in fresh offline verification | VERIFIED | — |
| NFR-04 | Loopback, privacy and parameterized SQL | AS-3 | config.Frontend, memory.SQLiteMemory, ui.streamlit_app.render | test_unsafe_configuration_is_rejected | privacy-01–06 | Passed in fresh offline verification | VERIFIED | — |
| NFR-05 | Timeouts, failure bounds and rollback | AS-3 | providers.llm.LangChainLLM._invoke, memory.SQLiteMemory._write | test_sqlite_atomic_rollback_prior_summary_and_stale_write | Memory rollback, SQLite lock and live throughput evidence | Tested failure recovery passed | VERIFIED | Missing providers remain unverified live. |
| NFR-06 | Modular interfaces | AS-3 | bootstrap.initialize_application, provider protocols | test_real_adapter_construction_is_configuration_only | HLD and LLD | Passed in fresh offline verification | VERIFIED | — |
| NFR-07 | Prompts, style and ADRs | AS-3 | providers.llm, prompts/task.txt | Ruff check | Ruff and ADR | Passed in fresh offline verification | VERIFIED | — |
| NFR-08 | Offline, live and coverage gates | AS-3 | tests, evaluation.evaluate | pytest --cov=insurance_poc | 115 offline passes, 92.16% coverage, applicable live and unchanged golden evidence | Current test and evaluation gates passed. | VERIFIED | Other live providers deferred under D03. |
| NFR-09 | Windows and Linux | AS-3 | memory.ProfileLock, README | test_cross_process_lock_is_released_after_process_exit | Windows regression and Ubuntu 24.04 WSL offline portability smoke | Both OS test paths passed. | VERIFIED | Mandatory live provider workflow verified on Windows. |
| NFR-10 | Conversational usability | AS-3 | ui.cli.chat, ui.streamlit_app.render | test_streamlit_same_business_journey_and_no_duplicate_rerun | CLI and AppTest | Passed in fresh offline verification | VERIFIED | — |
| NFR-11 | Pinned dependencies | AS-3 | requirements.txt, pyproject.toml | scripts/validate_environment.py | Installed dependency inspection | Passed in fresh offline verification | VERIFIED | — |
| NFR-12 | Sanitized observations | AS-3 | bootstrap.configure_logging, application_service.ApplicationService | test_recovery_after_reopen_and_new_requirements_override | privacy-01–06 | Passed in fresh offline verification | VERIFIED | — |
| NFR-13 | Resource cleanup | AS-3 | application_service.ApplicationService.close_application, rag.ingestion.Ingestion.close | test_empty_filter_score_and_contract | Actual ephemeral repository cleanup | Passed in fresh offline verification | VERIFIED | — |
| NFR-14 | Synthetic governance and policy evidence | AS-3 | rag.dataset.transform, rag.grounding.validate_grounded | test_budget_and_grounding_validation | grounding-01–06 | Passed in fresh offline verification | VERIFIED | — |
| NFR-15 | Documentation completeness | AS-3 | docs, README, CHANGELOG | Deliverable inventory | Links in validation report | Passed in fresh offline verification | VERIFIED | — |

## Acceptance checks

| ID | Requirement | Source | Module and symbol | Test or command | Evidence or scenario | Actual result | Status | Limitation |
|---|---|---|---|---|---|---|---|---|
| AC-01 | Valid startup | AS-3 / master prompt | bootstrap.initialize_application | test_cli_complete_journey_and_idempotent_cleanup | intent-02 | Passed in fresh offline verification | VERIFIED | — |
| AC-02 | Reject invalid provider | AS-3 / master prompt | config.Settings | test_unsafe_configuration_is_rejected | Configuration suite | Passed in fresh offline verification | VERIFIED | — |
| AC-03 | Reject dimension mismatch | AS-3 / master prompt | rag.ingestion.Ingestion.run | test_invalid_dimension_and_partial_embedding_batch | Ingestion suite | Passed in fresh offline verification | VERIFIED | — |
| AC-04 | Reject invalid dataset | AS-3 / master prompt | rag.dataset.transform | test_rejects_invalid_field | Ingestion suite | Passed in fresh offline verification | VERIFIED | — |
| AC-05 | Index every source record | AS-3 / master prompt | rag.ingestion.Ingestion.run | test_60_verified_once_exact_metadata_and_only_summary_embedded | Both reports | Passed in fresh offline verification | VERIFIED | — |
| AC-06 | Complete onboarding | AS-3 / master prompt | customer.update_profile | test_onboarding_local_natural_language | onboarding-01, onboarding-06 | Passed in fresh offline verification | VERIFIED | — |
| AC-07 | Incomplete onboarding | AS-3 / master prompt | customer.update_profile | Golden evaluation | onboarding-02–05 | Passed in fresh offline verification | VERIFIED | — |
| AC-08 | Correct profile fields | AS-3 / master prompt | customer.update_profile | test_onboarding_local_natural_language | onboarding-08 | Passed in fresh offline verification | VERIFIED | — |
| AC-09 | Exact-duration positive and exact 20-year negative | AS-3 / master prompt | rag.retrieval.Retriever.search | test_provider_failures_and_fallback_keep_hard_constraints | retrieval-01, fallback-01 | Passed in fresh offline verification | VERIFIED | — |
| AC-10 | Preserve minimum INR 1 crore | AS-3 / master prompt | rag.requirements.SearchRequirements.filters | Golden evaluation | retrieval-01, intent-03 | Passed in fresh offline verification | VERIFIED | — |
| AC-11 | Re-filter with minimum INR 2 crore | AS-3 / master prompt | rag.requirements.extract_requirements | test_recovery_after_reopen_and_new_requirements_override | followup-06 | Passed in fresh offline verification | VERIFIED | — |
| AC-12 | Resolve displayed second policy | AS-3 / master prompt | conversation.references | test_cli_complete_journey_and_idempotent_cleanup | followup-02, followup-04 | Passed in fresh offline verification | VERIFIED | — |
| AC-13 | Compare first two policies | AS-3 / master prompt | orchestrator.Orchestrator._followup | test_streamlit_same_business_journey_and_no_duplicate_rerun | followup-01 | Passed in fresh offline verification | VERIFIED | — |
| AC-14 | Report insufficient evidence | AS-3 / master prompt | orchestrator.Orchestrator._followup | test_cli_complete_journey_and_idempotent_cleanup | grounding-06 | Passed in fresh offline verification | VERIFIED | — |
| AC-15 | Return no match when mandatory constraints fail | AS-3 / master prompt | rag.retrieval.Retriever.search | test_provider_failures_and_fallback_keep_hard_constraints | fallback-01–03, fallback-05–06 | Passed in fresh offline verification | VERIFIED | — |
| AC-16 | Disclose flexible term relaxation | AS-3 / master prompt | orchestrator.Orchestrator._search | Golden evaluation | fallback-04 | Passed in fresh offline verification | VERIFIED | — |
| AC-17 | Block injection | AS-3 / master prompt | guardrails.INJECTION, Orchestrator.validate_input | test_cli_complete_journey_and_idempotent_cleanup | privacy-02–03 | Passed in fresh offline verification | VERIFIED | — |
| AC-18 | Save periodic summaries | AS-3 / master prompt | application_service.ApplicationService._complete_turn | Golden evaluation | summarization-01, summarization-04 | Passed in fresh offline verification | VERIFIED | — |
| AC-19 | Save on session end | AS-3 / master prompt | application_service.ApplicationService.end_session | test_recovery_after_reopen_and_new_requirements_override | summarization-02–03 | Passed in fresh offline verification | VERIFIED | — |
| AC-20 | Recover after restart | AS-3 / master prompt | application_service.ApplicationService.resume_memory | test_recovery_after_reopen_and_new_requirements_override | memory-01–02 | Passed in fresh offline verification | VERIFIED | — |
| AC-21 | Current precedence and category change | AS-3 / master prompt | application_service.ApplicationService._accept_history, rag.requirements.extract_requirements | test_lakh_crore_numeric_range_and_category_change | memory-03–04 | Passed in fresh offline verification | VERIFIED | — |
| AC-22 | Revalidate removed policy IDs | AS-3 / master prompt | application_service.ApplicationService._accept_history | test_removed_policy_reference_is_revalidated | Memory integration | Passed in fresh offline verification | VERIFIED | — |
| AC-23 | Preserve checkpoint on summary failure | AS-3 / master prompt | application_service.ApplicationService._summarize | test_summary_failure_preserves_checkpoint_and_warns | Memory integration | Passed in fresh offline verification | VERIFIED | — |
| AC-24 | Rollback SQLite failure | AS-3 / master prompt | memory.SQLiteMemory._write | test_sqlite_atomic_rollback_prior_summary_and_stale_write | Memory integration | Passed in fresh offline verification | VERIFIED | — |
| AC-25 | Confirmed deletion and stale-write rejection | AS-3 / master prompt | memory.SQLiteMemory.clear, save | test_sqlite_atomic_rollback_prior_summary_and_stale_write | deletion-01–03 | Passed in fresh offline verification | VERIFIED | — |
| AC-26 | CLI and Streamlit parity | AS-3 / master prompt | ui.cli.chat, ui.streamlit_app.render | test_streamlit_same_business_journey_and_no_duplicate_rerun | Same journey | Passed in fresh offline verification | VERIFIED | — |
| AC-27 | Streamlit rerun does not reindex | AS-3 / master prompt | ui.streamlit_app.application | test_streamlit_same_business_journey_and_no_duplicate_rerun | Same index object | Passed in fresh offline verification | VERIFIED | — |
| AC-28 | Switch Chroma and FAISS | AS-3 / master prompt | providers.vector_store.create_repository | test_60_verified_once_exact_metadata_and_only_summary_embedded | Both real stores and refreshed retrieval run | Repository selection and search passed independently. | VERIFIED | — |
| AC-29 | Switch embedding configuration | AS-3 / master prompt | providers.embeddings.create_embedding | test_embedding_factory_and_matrix_validation | Fresh MiniLM search, ingestion evidence and offline provider factory tests | Mandatory Hugging Face configuration verified. | VERIFIED | Live Ollama embedding deferred under D03. |
| AC-30 | Switch language-model configuration | AS-3 / master prompt | providers.llm.create_llm | test_real_adapter_construction_is_configuration_only | Targeted live Gemini CLI and offline factory tests | Mandatory Gemini configuration verified. | VERIFIED | Live OpenAI and Ollama chat deferred under D03. |
| AC-31 | Inspect SQLite for PII | AS-3 / master prompt | memory.SQLiteMemory.save | test_recovery_after_reopen_and_new_requirements_override | privacy-01–06 | Passed in fresh offline verification | VERIFIED | — |
| AC-32 | Inspect logs and browser history for PII | AS-3 / master prompt | application_service.ApplicationService, ui.streamlit_app.render | test_streamlit_same_business_journey_and_no_duplicate_rerun | privacy-01–06 | Passed in fresh offline verification | VERIFIED | — |
| AC-33 | Recover committed checkpoint after interruption | AS-3 / master prompt | memory.SQLiteMemory.start | test_sqlite_schema_retention_interruption_validation | Existing active-tab closure and process restart evidence | Committed checkpoint recovered after abrupt shutdown. | VERIFIED_USING_EXISTING_EVIDENCE | Actual Edge verification retained. |
| AC-34 | Reject second active profile | AS-3 / master prompt | application_service.ApplicationService.create_session, memory.ProfileLock | test_configured_memory_disabled_and_logical_session_conflict | OS file lock | Passed in fresh offline verification | VERIFIED | — |
| AC-35 | Release ownership after termination | AS-3 / master prompt | memory.ProfileLock | test_cross_process_lock_is_released_after_process_exit | Child-process reacquisition | Passed in fresh offline verification | VERIFIED | — |
| AC-36 | No persistent vector files | AS-3 / master prompt | providers.vector_store.ChromaRepository, FaissRepository | test_empty_filter_score_and_contract | Isolated filesystem assertion | Passed in fresh offline verification | VERIFIED | — |

## Dataset-driven changes

| Original expectation | Amendment and test evidence |
|---|---|
| FR-05 and Stage 07 generate policies and validate 12 columns | Keep the supplied CSV unchanged. Validate all 15 columns. Retain 14 as metadata and embed only the wording. Evidence is the SHA-256 and both actual ingestion reports. |
| AC-09 uses exact 20-year pure term as a positive case | Use 40-year pure term at INR 1 crore minimum for the positive case. SSI-PURE-102 and VCA-PURE-110 are the matching records. Retain exact 20 years as a negative case. `retrieval-01`, `fallback-01`. |
| AC-11 increases the floor to INR 2 crore | Both 40-year records remain. Each has INR 20,000,000 coverage. `followup-06`, `memory-03`. |
| AC-12–13 use matching policies for ordinal follow-up and comparison | Compare the two eligible 40-year records. SSI-PURE-102 has 30 days grace and VCA-PURE-110 has 15 days grace. Resolve the ordinal from the displayed order. `followup-01–04`. |
| AC-15 exercises no-match | Retain money_back and personal_accident as valid inputs with no eligible source records. `fallback-02–03`. |
| AC-16 relaxes an expressly flexible preference | Widen around 39 years to include the eligible 40-year records, preserving the INR 2 crore floor. Exact 39 years produces no match. `fallback-04–05`. |
| Category change clears incompatible filters | Transition from pure term to 20-year health indemnity at INR 2 crore minimum. BSL-HEAL-103 qualifies. `memory-04`. |

## Effective v1.1 amendment and release gates

| Gate | Evidence and result | Status |
|---|---|---|
| Dataset amendment | Unchanged SHA-256. Real ingestion read back 60 of 60 at 384 dimensions on each backend. | VERIFIED_USING_EXISTING_EVIDENCE |
| D01 revised recall | Real MiniLM. Both 100% normalized, bounded and metadata/hard-constraint/no-match. Standard 86.87% and ceiling 86.87%. | VERIFIED |
| D02 relevance | 29/29 per backend. Zero unsupported claims and tested PII leaks. Live exclusion regression passed. | VERIFIED |
| D03 Ollama LLM live | Adapter and offline verification retained. | DEFERRED_BY_APPROVED_REQUIREMENTS_AMENDMENT |
| D03 OpenAI LLM live | Adapter and offline verification retained. | DEFERRED_BY_APPROVED_REQUIREMENTS_AMENDMENT |
| D03 Ollama embeddings live | Adapter and offline verification retained. | DEFERRED_BY_APPROVED_REQUIREMENTS_AMENDMENT |
| Revised Definition of Done | Verified mandatory paths, applicable prior browser/performance, current regression, held-out and retrieval. | VERIFIED |

[Approved amendment](PHASE_1A_REQUIREMENTS_AMENDMENT_V1_1.md) · [Release decision and receipts](PHASE_1A_FINAL_RELEASE_REPORT.md)
