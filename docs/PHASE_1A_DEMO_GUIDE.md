# Phase 1A demonstration guide

Run from the repository root in Windows PowerShell. Install the pinned dependencies and editable application with Python 3.11 or later.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -e .
```

## Live CLI or Streamlit

Use an authorized `GEMINI_API_KEY` supplied through the environment or a local `.env`. Keep the value out of commands that log it. The default embedding model is loaded from the local Hugging Face cache. It was downloaded and verified during the previous campaign.

```powershell
$env:LLM__PROVIDER = 'gemini'
$env:LLM__MODEL = 'gemini-3.5-flash-lite'
$env:EMBEDDING__PROVIDER = 'huggingface'
$env:EMBEDDING__MODEL = 'sentence-transformers/all-MiniLM-L6-v2'
$env:VECTOR_STORE__PROVIDER = 'chroma' # Select 'faiss' to demonstrate that backend.
.\.venv\Scripts\python.exe -m insurance_poc validate-config
.\.venv\Scripts\python.exe -m insurance_poc cli
```

End the CLI session before using the same memory profile in Streamlit. Start the web interface and open [http://127.0.0.1:8501](http://127.0.0.1:8501).

```powershell
.\.venv\Scripts\python.exe -m insurance_poc web
```

## Synthetic customer journey

1. Enter `first name: Mira, last name: Verma, date of birth: 1991-05-17, phone: +919876543210, email: mira@example.test, country: India`.
2. Ask `Find a 40-year pure term policy with minimum 1 crore coverage`. Expect `SSI-PURE-102` and `VCA-PURE-110` with exact UIN citations.
3. Ask `Compare the first two policies`, then `What is the grace period of the second policy?`.
4. Ask `Increase minimum coverage to INR 2 crore`. Both records satisfy that coverage.
5. Ask `Find an exact 20-year pure term policy with minimum 2 crore coverage`. Expect no match.
6. Search for the 40-year policies again to leave a positive preference in memory, then type `exit`. The application attempts to save the latest sanitized summary to SQLite. The default path is `data/memory/agent_memory.db`.
7. Restart using the same memory path, reenter the synthetic onboarding data, then type `resume` and `confirm resume`.
8. Type `clear memory` followed by `confirm clear memory` to delete the stored summaries. Use your temporary demo profile if other local summaries should be preserved.

## Offline demonstration

```powershell
.\.venv\Scripts\python.exe -m insurance_poc cli --offline
```

The offline CLI uses deterministic providers and a disposable memory directory. Use the live configuration and a persistent SQLite path for a restart-and-resume demo. The Streamlit entry point uses configured providers.

## Troubleshooting

- If configuration fails, confirm the provider and model environment variables and check that Gemini's credential is available.
- If embedding startup fails, confirm that the exact MiniLM model is present in the local cache. For an authorized cache setup, run `python -c "from huggingface_hub import snapshot_download; snapshot_download('sentence-transformers/all-MiniLM-L6-v2', allow_patterns=['*.json','model.safetensors','vocab.txt'])"` in the installed environment.
- If the profile is busy, end the other CLI or browser session. Use `exit` to request a final summary checkpoint.
- If port 8501 is busy, set `$env:FRONTEND__PORT = '8502'` and visit the matching loopback URL.
- Verify isolated real ingestion with `python -m insurance_poc ingest --vector chroma` or `python -m insurance_poc ingest --vector faiss`. Each command builds a temporary in-memory index.

Use synthetic inputs for demos. Full cloud evaluation and verification should use the documented shared request ledger. [Provider verification and run settings](LIVE_PROVIDER_VERIFICATION_REPORT.md)
