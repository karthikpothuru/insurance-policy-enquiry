# Phase 1A security assurance

## Findings and fixes

- An unknown policy type could pass the typed consistency check when the category was omitted. Explicit allowlisting now rejects unknown values, including text attempting to turn stored memory into instructions.
- Context previously removed mandatory typed constraints when evidence filled the budget. The builder now reserves the constraints first, drops optional history or wording when necessary, and rejects unsafe recent and historical signals. Authoritative facts remain typed and intact.
- The live campaign uses a cross-process SQLite counter at the Gemini HTTP request boundary. It counts transport attempts, including retries. The counter refuses further transport at the authorized ceiling. It contains only the cap and the attempt count.
- A dependency audit initially returned 57 findings across seven packages. Patched compatible dependencies were installed for Streamlit, Pillow, the OpenAI adapter, Pydantic Settings, Sentence Transformers and pytest. The follow-up scanner returned five ChromaDB records, including one duplicated advisory. No fixed version was returned by the scanner. The reviewed advisories concern exposed Chroma server features. This application uses `EphemeralClient` directly, publishes no Chroma service, and exposes only the loopback Streamlit interface.

## Verified boundaries

Offline regression validates numeric and citation corruption, poisoned document wording and memory input, confirmation before memory deletion, generation counters, rollback, ownership, local PII extraction and sanitization. The actual browser run used only synthetic identity input. It verified that the retained chat view did not display the test profile markers and that a competing browser or CLI could not claim the active profile. The golden runner checks synthetic markers in user-visible outputs, logs and SQLite dumps. The LLM adapter's tested boundary emits canonical signals and validated policy evidence. Queries for the embedding model are built from typed insurance fields. No customer input is added to vectors.

## Residual scope

These findings apply to the tested data, phrases, dependencies and process boundaries. Names without distinctive syntax, unseen obfuscations, broader malicious-input variants and physical forensic erasure are outside the evidence. The application uses an OS-backed profile lock and SQLite logical deletion. The original test dataset remained the only file under `data/` after the checks.

[Original dependency audit](../evals/reports/closure-dependency-audit.json) · [Follow-up audit](../evals/reports/closure-dependency-audit-after.json) · [Offline evaluation](../evals/reports/offline-evaluation.json) · [Browser evidence](../evals/reports/closure-browser.json)
