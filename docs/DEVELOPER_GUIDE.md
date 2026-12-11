# Developer guide

Start at `insurance_poc.__main__.main`. `initialize_application` reads settings, creates an embedding adapter, builds and verifies the ephemeral repository, checks chat capabilities and initializes memory. The presentation adapter opens a session and submits `Message` objects to `ApplicationService`.

The composition root resembles dependency injection in a Java application. Provider creation functions act as factories, Python protocols resemble Java interfaces, and SQLite and vector adapters implement repository contracts. Pydantic models serve as validated request and response DTOs.

- Add an LLM or embedding implementation behind its protocol. Register it in the factory and add configuration and contract checks.
- Add a future vector backend behind `VectorRepository`. Enforce eligible-candidate ranking, stable IDs and normalized scores. Any future persistence needs separate lifecycle choices.
- Change model instructions in `src/insurance_poc/prompts/task.txt` and task-specific operation strings. Preserve canonical input boundaries.
- Extend requirements and `Retriever` together when adding a supported constraint.
- Extend SQLite through an explicit schema migration and new validation for structured summaries.
- Change guardrails before any affected provider call. Add coverage for allowed actions and rejected inputs.
- Add evaluation scenarios to `evals/golden_dataset.json`. Derive expected facts from the source CSV and acceptance rules.
- Add a frontend by adapting `Message` and `Reply`. A future REST adapter would call the same service methods and supply its own transport lifecycle.

Run the isolated suite and review the [test plan](TEST_PLAN.md) before publishing results.

## Closure tools

Run `python scripts/retrieval_closure.py` for CSV-judged retrieval, `python scripts/live_closure.py --cutoff 175` for budgeted live golden evaluation, `python scripts/performance_closure.py` for repeated measurements and `python scripts/browser_closure.py` for the authorized installed-Edge test. The browser tool uses Playwright as a test-only dependency. If the loopback browser starts but the app shows a provider error, check whether model weights, credentials and the shared ledger are available. [Closure evidence](PHASE_1A_FINAL_RELEASE_REPORT.md)
