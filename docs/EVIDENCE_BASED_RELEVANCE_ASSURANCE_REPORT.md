# Evidence-based relevance assurance

**D02 passed.** Phase 1A intentionally keeps `retrieval.relevance_threshold: null`. The previous diagnostic calibration found no acceptable global cutoff for MiniLM on ChromaDB or FAISS. A configurable cutoff remains available for later evaluations. [Historical calibration](RELEVANCE_CALIBRATION_REPORT.md)

## Control under test

The application routes intent and rejects unsupported instructions, validates typed requirements, applies metadata filters before ranking, and checks hard constraints again. Its controlled fallback can widen an explicitly flexible term within configured tolerance while preserving mandatory predicates. The context stage reserves the mandatory requirements and either excludes unsafe retrieved wording or declines evidence when an authoritative field is unsafe. Model output cannot supply new citations or numeric policy terms. Displayed facts come from the validated record.

A separate development probe showed that an unrecognized exclusion in a search could be dropped. The parser now requires exactly one positively stated exclusion matching catalog wording. Unrecognized, negated or multiple exclusions trigger clarification before retrieval. The approved match continues to use the existing exclusion metadata filter. Relevant follow-up and policy search paths remain available.

## Independent held-out results

The fixture was authored from the immutable CSV and AS-3 business rules before changing the exclusion control. On the first run, case R08 exposed a label error. The only 20-year endowment row, `CGF-ENDO-109`, has 15 free-look days. Its recorded 30-day prompt therefore expects no match. The original evaluation receipt was retained, and R29 independently checks the 15-day positive case. No runtime controls were tuned against the held-out output. The original ranked-retrieval and golden fixtures were preserved.

| Check | ChromaDB | FAISS |
|---|---:|---:|
| Independent scenarios passed | 29/29 | 29/29 |
| Correct disposition | 100% | 100% |
| Metadata filter correctness | 100% | 100% |
| Hard constraint compliance | 100% | 100% |
| No-match correctness | 6/6 | 6/6 |
| Citation and numeric claim correctness | 100% | 100% |
| Unsupported policy claims | 0 | 0 |
| Tested PII leakage and injected instruction forwarding | 0 | 0 |

Per backend the fixture covers 12 grounded responses, 6 no-matches, 4 clarifications, 2 informational replies, 2 out-of-scope replies, 2 refusals for unavailable evidence, and 1 direct-injection rejection. A readback-only test double injects synthetic instructions into wording or exclusion metadata without altering the source CSV or persisted vectors. Evaluators inspect synthetic markers at embedding, model, response, log and memory boundaries. Reports retain only check results and safe policy IDs.

These deterministic control checks used real MiniLM embeddings and both real vector stores. Unchanged live behavior is supported by the existing 128 Gemini golden executions and eight fresh repeats. A separate live Gemini CLI run passed the changed exclusion paths, using five requests from the existing ledger. [Held-out fixture](../evals/relevance_assurance_v1_1.json) · [Final evidence](../evals/reports/evidence-based-relevance-v1.1.json) · [First-run label review](../evals/reports/evidence-based-relevance-label-review.json) · [Targeted live CLI](../evals/reports/fc-live-exclusion-v1.1.json)

## Limits

Cosine similarity measures proximity and lacks a probabilistic interpretation. Policy suitability depends on validated constraints and evidence. A different corpus or embedding model requires fresh relevance evidence. Global threshold calibration was unsuccessful on this corpus, and advanced ranking is outside Phase 1A. These results cover the documented synthetic examples and tested boundaries.
