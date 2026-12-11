# High-level design

## Application architecture

```mermaid
flowchart LR
  CLI --> Service
  Streamlit --> Service
  Service --> Orchestrator
  Orchestrator --> Retrieval
  Orchestrator --> Evidence
  Orchestrator --> Memory
```

## Provider abstraction

```mermaid
flowchart LR
  Factory --> LLM
  LLM --> Ollama
  LLM --> Gemini
  LLM --> OpenAI
  Factory --> Embedding
  Embedding --> HuggingFace
  Embedding --> LocalOllama[Ollama embeddings]
  Factory --> Vector
  Vector --> Chroma
  Vector --> FAISS
```

## Local deployment

```mermaid
flowchart LR
  Browser -->|127.0.0.1| Web[Streamlit]
  Terminal --> CLI
  Web --> Resources[Process resources]
  CLI --> Resources
  Resources --> CSV[(Supplied CSV)]
  Resources --> SQLite[(Local SQLite)]
  Resources --> Provider[Configured LLM endpoint]
```

## Data ingestion

```mermaid
flowchart LR
  CSV --> Hash[Read and fingerprint bytes]
  Hash --> Validate[Validate 15 fields and 60 rows]
  Validate --> Documents[LangChain documents]
  Documents --> Embed[Embed summaries in batches]
  Embed --> Stage[Build temporary index]
  Stage --> Check[Validate IDs, text, metadata and counts]
  Check --> Ready
```

## Semantic retrieval

```mermaid
flowchart LR
  Request --> Canonical[Local structured requirements]
  Canonical --> Filter[Metadata constraints]
  Canonical --> Query[Embed canonical query]
  Filter --> Rank[Cosine ranking of eligible records]
  Query --> Rank
  Rank --> Result
  Rank -->|Empty with flexible term| Relax[Widen flexible term]
  Relax --> Filter
```

## Context engineering

```mermaid
flowchart LR
  Instructions --> Budget
  Operation --> Budget
  Evidence --> Budget
  Constraints --> Budget
  Recent --> Budget
  Historical --> Budget
  Budget --> StructuredOutput
```

## Working memory

```mermaid
flowchart LR
  Session --> Profile[Identity in RAM]
  Session --> Filters[Current requirements]
  Session --> Order[Displayed IDs]
  Session --> Turns[Sanitized turn signals]
  Turns --> Checkpoint
```

## SQLite persistence

```mermaid
erDiagram
  MEMORY_PROFILES ||--o{ CONVERSATION_SESSIONS : owns
  CONVERSATION_SESSIONS ||--o| CONVERSATION_SUMMARIES : has
```

## Recovery

```mermaid
sequenceDiagram
  participant User
  participant App
  participant SQLite
  User->>App: Complete onboarding and request resume
  App->>SQLite: Find latest committed prior summary
  App->>User: Show historical preferences
  User->>App: Confirm resume
  App->>App: Revalidate policy references and preserve current constraints
```

## Guardrails

```mermaid
flowchart LR
  Input --> LocalSignals
  LocalSignals --> Intent
  Intent --> AllowlistedFilters
  AllowlistedFilters --> ValidatedEvidence
  ValidatedEvidence --> CheckStructuredOutput
  CheckStructuredOutput --> RenderFromSource
```

## Observability

```mermaid
flowchart LR
  Ingestion --> Metrics[Counts, latency, fingerprint]
  Conversation --> Metrics
  SQLite --> Metrics
  Guardrails --> Metrics
  Metrics --> Console
```

## Presentation integration

```mermaid
flowchart LR
  Terminal -->|Message| Service
  Browser -->|Message and request ID| Service
  Service -->|Validated reply| Terminal
  Service -->|Safe Markdown| Browser
```

## Closure execution boundary

The release evaluation runs the existing application with isolated SQLite and a real in-process vector store. Authorized Gemini traffic can use a shared HTTP-attempt ledger across the runner and actual Streamlit subprocess. The safeguard is external to catalog data and user memory. Calibration reads the existing vector score contracts and leaves the production threshold unset when the held-out judgments do not support deployment.
