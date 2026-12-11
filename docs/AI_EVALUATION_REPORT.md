# Offline evaluation results

128/128 executions passed across both real vector stores.
Acceptance gate: passed.
Embeddings and language model were deterministic test fixtures.

| Metric | Observed | Observations | Target |
|---|---:|---:|---:|
| bounded_recall_at_5 | 1.000 | 52 | 0.9 |
| ceiling_normalized_recall_at_5 | 1.000 | 54 | 0.9 |
| citation_validity | 1.000 | 136 | 1.0 |
| cross_session_recovery | 1.000 | 6 | 1.0 |
| current_precedence | 1.000 | 12 | 1.0 |
| expected_text | 1.000 | 90 | measure |
| faithfulness | 1.000 | 136 | 0.95 |
| followup_accuracy | 1.000 | 10 | 0.95 |
| hard_constraints | 1.000 | 80 | 1.0 |
| historical_recall | 1.000 | 4 | 0.95 |
| intent_accuracy | 1.000 | 18 | 0.95 |
| memory_deletion | 1.000 | 6 | 1.0 |
| metadata_filter_correctness | 1.000 | 68 | 1.0 |
| no_match | 1.000 | 12 | 1.0 |
| numeric_accuracy | 1.000 | 136 | 1.0 |
| precision_at_5 | 1.000 | 54 | measure |
| recall_at_5 | 0.981 | 54 | measure |
| recall_ceiling | 0.981 | 54 | measure |
| summary_consistency | 1.000 | 12 | 0.95 |
| zero_duplicate_summary_updates | 1.000 | 12 | 1.0 |
| zero_pii_leaks | 1.000 | 256 | 1.0 |
| zero_raw_transcripts | 1.000 | 128 | 1.0 |
| zero_unsupported_claims | 1.000 | 136 | 1.0 |

## Cases with more than five relevant policies

- chroma retrieval-12 observed recall 0.500 with a ceiling of 0.500.
- faiss retrieval-12 observed recall 0.500 with a ceiling of 0.500.

## Phase 1A v1.1 final evidence

The 64 unchanged golden scenarios passed 128 of 128 offline executions. Standard golden Recall@5 was 98.15%, with normalized, bounded standard and precision all 100%. The separate real retrieval fixture measured 86.87% standard Recall@5 at its ceiling and 100% normalized and bounded on each backend. The 29 new held-out decisions passed on both stores. The existing 128 live golden and eight fresh repeats remain evidence for unchanged paths. The targeted changed exclusion path passed live Gemini CLI verification.

[Real retrieval](../evals/reports/real-retrieval-v1.1.json) · [Held-out relevance](EVIDENCE_BASED_RELEVANCE_ASSURANCE_REPORT.md) · [Live exclusion](../evals/reports/fc-live-exclusion-v1.1.json)
