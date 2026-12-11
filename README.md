# Insurance Policy Enquiry Assistant

A local Phase 1A training application for conversational search over a supplied synthetic insurance catalog. It supports CLI and Streamlit chat, interchangeable LLM and embedding providers, ChromaDB or FAISS, and SQLite summary memory.

## Install

Run from the repository root with Python 3.11 or later. Python 3.13.7 on Windows was used for the release checks.

**PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -e .
Copy-Item .env.example .env
```

**Linux**

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -e .
cp .env.example .env
```

Set `LLM__MODEL` in `.env` to a model already installed in Ollama. The default Hugging Face embedding model must be available in the local model cache. See the [provider guide](docs/PROVIDER_INTEGRATION_GUIDE.md) for other providers. On Windows, invoke the virtual environment Python directly or activate it before running the commands below.

## Run

```bash
python -m insurance_poc validate-config
python -m insurance_poc ingest
python -m insurance_poc cli
python -m insurance_poc web
```

Streamlit listens at [http://127.0.0.1:8501](http://127.0.0.1:8501). Use synthetic identity details. For an offline terminal walkthrough with disposable memory, run `python -m insurance_poc cli --offline`.

## Verify

```bash
python -m insurance_poc ingest --offline --vector chroma --report evals/reports/ingestion-chroma.json
python -m insurance_poc ingest --offline --vector faiss --report evals/reports/ingestion-faiss.json
python -m pytest
python -m pytest --cov=insurance_poc --cov-report=term-missing
python -m insurance_poc evaluate
python -m insurance_poc benchmark
python -m ruff check .
```

After ingest exits, its temporary index is released. The chat application builds its own index from the same source.

- [Requirements](docs/REQUIREMENTS.md) and [traceability](docs/REQUIREMENTS_TRACEABILITY.md)
- [Validation evidence](docs/VALIDATION_REPORT.md) and [evaluation results](docs/AI_EVALUATION_REPORT.md)
- [User guide](docs/USER_GUIDE.md) and [developer guide](docs/DEVELOPER_GUIDE.md)

## Release closure checks

The preceding Windows campaign supplied live Gemini/MiniLM and actual localhost Edge evidence. The final v1.1 verification includes 115 offline tests and 42 Ubuntu WSL portability checks. Phase 1A is Complete — Training POC. See the [release decision](docs/PHASE_1A_FINAL_RELEASE_REPORT.md) for the approved provider deferrals and relevance evidence and the [run parameters](docs/LIVE_PROVIDER_VERIFICATION_REPORT.md) for gated commands.

## Phase 1A v1.1 training POC

See the [demo guide](docs/PHASE_1A_DEMO_GUIDE.md) for the actual Gemini and offline CLI commands, localhost Streamlit walkthrough, policy examples and memory recovery. [Final release evidence](docs/PHASE_1A_FINAL_RELEASE_REPORT.md)
