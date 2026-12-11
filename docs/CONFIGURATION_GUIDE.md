# Configuration guide

Load settings from the operating-system environment, then `.env`, then `config/application.yaml`, then application defaults. The `__` separator addresses nested settings. `Settings` in `src/insurance_poc/config.py` defines the available keys and tests reject unsafe overrides.

| Section | Common controls |
|---|---|
| llm | provider, explicit model, timeout, retries, output limit |
| embedding | provider, model, dimensions, batch size, device |
| vector_store | chroma or faiss, ephemeral cosine |
| dataset | immutable Phase 1A CSV path |
| retrieval | top-k, optional calibrated threshold, flexible term tolerance |
| context | model input and historical-memory budgets |
| memory | SQLite path, history capacity, checkpoint triggers, retention |
| frontend | localhost port |
| evaluation | golden dataset and acceptance thresholds |
| observability | console log level and optional usage data |

Configure API keys through `.env` or the environment, using `GEMINI_API_KEY` or `OPENAI_API_KEY`. The sanitized configuration output excludes both. Change providers by restarting the process. Keep `dimensions: auto` unless a specific deployment requires an exact assertion. Chroma and FAISS use the same ingestion contract.

`validate-config` checks configuration and required credentials without contacting an endpoint. `ingest` verifies the selected embedding and vector provider independently of the LLM.

## Verification settings

The live closure commands require `INSURANCE_ALLOW_CLOUD=1`, `INSURANCE_GEMINI_LEDGER` and `INSURANCE_GEMINI_CALL_LIMIT`, together with the normal provider/model settings. Use a new ledger path for each separately approved campaign. The YAML relevance threshold remains unset for the current fingerprint. [Authorized run parameters](LIVE_PROVIDER_VERIFICATION_REPORT.md)
