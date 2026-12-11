# Test plan

Run `python -m pytest --cov=insurance_poc --cov-report=term-missing` and `python -m ruff check .`. The source coverage target is 85%. Review the [validation report](VALIDATION_REPORT.md) for executed results.

- Unit tests verify configuration, provider selection, typed query construction, numeric normalization, local onboarding and evidence validation.
- Contract tests exercise actual ChromaDB and FAISS with cosine scores, strict filtering, stable lookup, duplicate rejection and cleanup.
- Integration tests exercise the full CSV, standalone ingest, rollback, checkpoint recovery and cross-process ownership.
- Adapter tests exercise the same business journey through CLI and Streamlit, including no duplicate processing on rerun.
- Golden scenarios use the supplied policy facts and a separately authored expected-outcome fixture.
- Live tests require explicit authorization and configured models. They are tracked independently from offline evidence.

Tests allocate temporary SQLite databases and locks. The real vector repository tests assert that an isolated working directory stays empty after use.

## Closure commands

Run `python -m pytest -m 'not live' --cov=insurance_poc`, `python -m insurance_poc evaluate`, `python scripts/retrieval_closure.py` and `python -m ruff check .`. On Windows use an isolated writable `--basetemp` if the default pytest directory has stale permissions. The gated live runner and actual Edge browser test use the shared authorized budget. [Provider commands](LIVE_PROVIDER_VERIFICATION_REPORT.md)
