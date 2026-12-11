# Memory data dictionary

| Table | Fields |
|---|---|
| memory_profiles | memory_id (primary key), created_at, updated_at, memory_generation |
| conversation_sessions | session_id (primary key), memory_id (foreign key), started_at, ended_at, status |
| conversation_summaries | summary_id (primary key), unique session_id (foreign key), summary_text, structured_summary_json, summary_version, last_summarized_turn, dataset_fingerprint, created_at, updated_at |

Schema version is stored in SQLite `user_version`. Session status is active, ended or interrupted. A summary contains structured insurance constraints, validated policy IDs, an unresolved-evidence status and the conversation outcome. The summary text is a deterministic view of these fields. Foreign-key cascades remove summaries when sessions are deleted. Timestamps use SQLite UTC values.

Payloads have no raw transcript or customer identity columns. The database, lock and SQLite runtime files live under `data/memory/` by default and are excluded from Git.

## Closure database isolation

The live Gemini request ledger is a separate SQLite file under the verification workspace. It stores only a limit and a count. The application retention and clear-memory operations apply to the isolated customer summary database and its generation, with no effect on the request ledger.
