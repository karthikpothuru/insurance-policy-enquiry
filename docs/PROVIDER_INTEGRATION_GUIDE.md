# Provider integration guide

| Provider | Model setting and prerequisite |
|---|---|
| Ollama chat | `LLM__PROVIDER=ollama` and an explicit `LLM__MODEL` installed on the configured server |
| Gemini chat | `LLM__PROVIDER=gemini`, an explicit `LLM__MODEL`, and `GEMINI_API_KEY` |
| OpenAI chat | `LLM__PROVIDER=openai`, an explicit `LLM__MODEL`, and `OPENAI_API_KEY` |
| Hugging Face embeddings | `EMBEDDING__PROVIDER=huggingface` and a cached Sentence Transformer |
| Ollama embeddings | `EMBEDDING__PROVIDER=ollama` and an installed `EMBEDDING__MODEL` |
| ChromaDB and FAISS | `VECTOR_STORE__PROVIDER=chroma` or `faiss` |

The default embedding configuration uses `sentence-transformers/all-MiniLM-L6-v2` and probes the actual dimensions. The application opens local cached weights. With explicit download authorization, use the model's normal distribution channel to populate the cache before startup. Hugging Face encoding is local synchronous inference. Ollama embedding HTTP calls use the configured timeout.

Production startup probes the chosen chat model with a structured response. The provider adapters use LangChain model integrations and report usage when available. Offline fixture mode uses token-hash embeddings and deterministic model responses. Restart regenerates the index with the chosen embedding configuration.

Opt-in live pytest requires `INSURANCE_RUN_LIVE=1` and the documented model variables in `tests/live/test_live_providers.py`. For cloud tests also set `INSURANCE_ALLOW_CLOUD=1` after authorizing calls. Preserve credential values outside source control.

## Closure provider status

Gemini 3.5 Flash-Lite and CPU MiniLM were verified with ChromaDB and FAISS. Ollama and OpenAI remain pending as live providers. The scanner found residual ChromaDB server advisories and the runtime uses an in-process ephemeral client. [Provider matrix](LIVE_PROVIDER_VERIFICATION_REPORT.md) · [Dependency evidence](SECURITY_ASSURANCE_REPORT.md)
