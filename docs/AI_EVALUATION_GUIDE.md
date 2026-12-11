# AI evaluation guide

Run `python -m insurance_poc evaluate`. The runner exercises independently authored scenarios against each real vector backend using the deterministic fixture model and embedding. Expected IDs and policy facts come from the supplied CSV and the reviewed golden fixture. Each scenario uses isolated temporary SQLite memory.

| Metric | Calculation |
|---|---|
| Recall@5 | Relevant IDs returned in first five divided by all independently relevant IDs. |
| Recall ceiling | Minimum of 5 and relevant size divided by relevant size. |
| Precision@5 | Relevant IDs in first five divided by the returned count, or zero for an empty positive result. |
| Metadata correctness and hard constraints | Expected eligible set membership, expected returned cardinality and asserted canonical field equality. |
| Citation validity | Rendered ID and UIN pairs agree with the independent manifest and returned order. |
| Numeric accuracy | Rendered policy numbers match the corresponding manifest values. |
| Faithfulness | Every inspected structured policy fact belongs to the cited manifest record. |
| Intent and follow-up | Expected intent equality and expected relationship to displayed policy order. |
| Summary consistency | Stored checkpoint versions, turns, and preferences match the golden assertions. |
| Historical recall, recovery and current precedence | Expected old or updated preferences observed at explicit workflow steps. |
| No-match and memory deletion | Expected empty result or absent checkpoint after confirmed deletion. |
| Privacy | Known synthetic contact signals absent from asserted reply, turn label, logs, and SQLite dump. |
| Unsupported claims and transcript persistence | Audited structured claims and schema/dump assertions show no unsupported policy fields or stored raw input fields. |
| Duplicate updates | Unique checkpoint per session and exact version/turn after duplicate request. |
| Performance | Scenario wall-clock duration. See the standalone benchmark for component p95. |

This evidence measures offline application behavior. Live-provider faithfulness, calibration and latency require a separate authorized run.

## Additional closure modes

`python scripts/retrieval_closure.py` measures independent CSV judgments with MiniLM. `python scripts/live_closure.py --cutoff 175` runs the original golden scenarios with Gemini and MiniLM. Add `--repeat-case retrieval-01 --repeat-case memory-02` for repeated fresh model requests. The cutoff is a scenario-launch cutoff. The shared HTTP ledger is the hard limit. Golden checks use explicit expected fields and deterministic source comparisons. Graded nDCG assigns gains of two for fully relevant, one for partial and zero otherwise. [Calibration design](RELEVANCE_CALIBRATION_REPORT.md) · [Authorization and models](LIVE_PROVIDER_VERIFICATION_REPORT.md)

## Active D01 retrieval gate

Run `python scripts/retrieval_closure.py` with cached MiniLM and the unchanged 18-query fixture. Each ranking uses five slots. Standard query recall divides unique relevant hits within K by the number of relevant IDs. Its achievable ceiling divides `min(K, relevant IDs)` by total relevant IDs. Ceiling-normalized recall divides unique relevant hits by the same achievable hit count. Bounded standard recall measures only queries with 1 through K relevant IDs. The acceptance metrics use arithmetic means across their eligible queries. Micro metrics pool hit counts and their denominators before division. Precision uses returned ranking slots as the denominator, including a duplicate slot if it occurs, while counting a relevant ID only once. Unreturned slots do not lower precision. Zero-relevance queries have no recall and are checked separately. Empty required subsets fail acceptance. All-positive standard recall and its ceiling are measured under v1.1.

The offline golden run applies the same revised recall gates. The held-out relevance runner uses real embeddings and both stores with a deterministic LLM so that policy-control checks can be reproduced. Existing and targeted live evidence is reported separately. [D01–D03 amendment](PHASE_1A_REQUIREMENTS_AMENDMENT_V1_1.md) · [Held-out control report](EVIDENCE_BASED_RELEVANCE_ASSURANCE_REPORT.md)
