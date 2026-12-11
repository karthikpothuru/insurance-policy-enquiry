# Low-level design

| Package | Responsibility |
|---|---|
| `config` | Typed YAML, environment and dotenv settings |
| `bootstrap` | Compose providers, verify ingestion and initialize memory |
| `application_service` | Public message protocol, ownership, commands, idempotency and checkpointing |
| `conversation`, `customer`, `orchestrator` | Local turn signals, sensitive extraction and controlled routing |
| `rag` | Source validation, ingestion, search constraints, retrieval and grounding |
| `providers` | LangChain chat, embedding and cosine repository adapters |
| `memory` | SQLite protocol, checkpoints, generations and lock |
| `ui` | Terminal and Streamlit adapters |

```mermaid
classDiagram
  ApplicationService --> Orchestrator
  ApplicationService --> Ingestion
  ApplicationService --> MemoryRepository
  ApplicationService --> ProfileLock
  Orchestrator --> LLMProvider
  Orchestrator --> Retriever
  Retriever --> EmbeddingProvider
  Retriever --> VectorRepository
  Ingestion --> VectorRepository
  SQLiteMemory ..|> MemoryRepository
  ChromaRepository ..|> VectorRepository
  FaissRepository ..|> VectorRepository
```

```mermaid
sequenceDiagram
  participant Adapter
  participant App
  participant Rag
  participant LLM
  participant SQLite
  Adapter->>App: Message(session_id, text, request_id)
  App->>App: Validate session and input
  App->>Rag: Filter and rank using canonical requirements
  Rag-->>App: Verified evidence
  App->>LLM: Structured evidence task
  App->>App: Validate facts and render source fields
  opt Checkpoint due
    App->>SQLite: Save with generation, version and turn checks
  end
  App-->>Adapter: Reply(text, customer_turn, intent, policy_ids)
```

`Message` holds one transient raw input. The process checks the logical session, optionally deduplicates via `request_id`, and returns a typed reply. Only the adapter-safe turn label and verified response are suitable for display history.

`VectorRepository` defines initialize, add, search, filtered search, lookup, count, clear, close and capabilities. Both adapters normalize input vectors and use cosine scores on [-1, 1]. Backend scores use six decimal places for ranking stability. FAISS constructs an eligible candidate index when a filter is present.

`LLMProvider` supports structured and text calls. `EmbeddingProvider` has separate document and query methods. Ingestion owns the index until verification passes. Application ownership remains bound to the same public session handle across logical chat resets.

For the SQLite schema and lifecycle, see [memory data dictionary](MEMORY_DATA_DICTIONARY.md) and [memory architecture](MEMORY_ARCHITECTURE.md). Invalid configuration blocks startup. A failed indexing attempt releases its staging repository. A failed summary save keeps the earlier checkpoint.

## Closure instrumentation

```mermaid
flowchart LR
  Browser[Streamlit subprocess] --> Adapter[Gemini adapter]
  Runner[Live verification runner] --> Adapter
  Adapter --> Hook[HTTP request hook]
  Hook --> Ledger[(Isolated attempt counter)]
  Hook --> Endpoint[Gemini endpoint]
```

The hook reserves an attempt atomically before the network transport. The limit is immutable for a ledger once created. Context construction reserves typed constraints before adding complete evidence. Ingestion evidence separates validation, embedding and index population/readback.
