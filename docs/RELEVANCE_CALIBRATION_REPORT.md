# Relevance calibration

Tested `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions) on ChromaDB and FAISS against the unchanged AS-3 manifest. Chroma supplies cosine distance and the adapter reports `1 - distance`. FAISS uses inner product on unit-normalized vectors. Both report cosine similarity with higher scores indicating closer vectors.

The fixture has seven calibration queries and eleven independently authored held-out queries. CSV predicates define fully relevant and partially relevant policies separately from the application parser. Calibration scores each raw query against all 60 records. Only fully relevant records count as positives for the threshold. The filtered retrieval check separately uses the application's canonical query and metadata predicates. This distinguishes semantic overlap from mandatory filter errors.

| Backend | Calibration queries | Held-out queries | Diagnostic threshold | Held-out TP / FP / TN / FN | Held-out precision | Held-out recall | Held-out false acceptance | Selected threshold |
|---|---:|---:|---:|---|---:|---:|---:|---|
| ChromaDB | 7 | 11 | 0.36 | 11 / 228 / 410 / 11 | 4.60% | 50.00% | 35.74% | None |
| FAISS | 7 | 11 | 0.36 | 11 / 228 / 410 / 11 | 4.60% | 50.00% | 35.74% | None |

Required calibration constraints were at least 95% positive recall and at most 10% false acceptance. No threshold met both on calibration. The highest calibration F1 candidate (0.387, 29 / 92 / 299 / 0) was carried into held-out evaluation for diagnosis and failed there as well. The application leaves `retrieval.relevance_threshold` unset. The result is model-, backend-, fixture- and fingerprint-specific. Scores do not express probabilities.

## Filtered retrieval

Both backends returned the same aggregate metrics.

| Metric | @1 | @3 | @5 |
|---|---:|---:|---:|
| Precision | 100.00% | 100.00% | 100.00% |
| Standard recall | 39.49% | 73.03% | 86.87% |
| Achievable recall ceiling | 39.49% | 73.03% | 86.87% |

MRR and Hit Rate@5 were 1.0. Graded nDCG@5 was 0.9303 using fully and partially relevant judgments. Graded ideal rankings can contain partial matches that the application's hard filters correctly exclude. Metadata correctness, hard constraints, no-match, and clarification decisions all passed. Standard Recall@5 on this expanded fixture fell below 90% because multiple relevant sets exceed the fixed top five. The original golden acceptance suite is reported independently.

```powershell
.\.venv\Scripts\python.exe scripts/retrieval_closure.py
```

[Judgments](../evals/retrieval_judgments.json) · [Real retrieval results](../evals/reports/real-retrieval.json) · [Threshold candidates and held-out results](../evals/reports/relevance-calibration.json)

## Effective v1.1 disposition

The diagnostic data above remains valid. D02 no longer requires a global cutoff. The separate 29-scenario held-out relevance control suite passed on both backends, supporting the intentional null configuration. D01 retains standard recall and its ceiling as reported metrics and accepts 100% ceiling-normalized and 100% bounded standard Recall@5 on both backends. [Effective requirements](PHASE_1A_REQUIREMENTS_AMENDMENT_V1_1.md) · [Held-out assurance](EVIDENCE_BASED_RELEVANCE_ASSURANCE_REPORT.md) · [Revised retrieval results](../evals/reports/real-retrieval-v1.1.json)
