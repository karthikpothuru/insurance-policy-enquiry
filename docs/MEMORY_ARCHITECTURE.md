# Memory architecture

The active session keeps its identity, constraints, displayed references and sanitized turn signals in RAM. SQLite holds a validated rolling summary and checkpoint. A checkpoint runs after five completed insurance turns, the configured token threshold, or an explicit save boundary such as exit or new chat.

A pending update combines the previous summary with current canonical preferences and newly completed turn signals. The transaction checks profile generation, session status, summary version and turn. Failure preserves the earlier committed summary. The recent-turn buffer is bounded and the application warns when unsaved context must be dropped.

A local OS-backed lock prevents simultaneous ownership for the same memory database across CLI and Streamlit processes. Within a still-running Streamlit process, a newly requested conversation can reclaim the profile after 30 minutes of inactivity. If the process terminates, the OS releases the lock. Historical recovery requires onboarding, a resume request and confirmation. The application checks historical policy IDs against the rebuilt index.

Confirmed deletion increments the profile generation and deletes historical sessions and summaries in one transaction. Stale tickets fail their write checks. Deletion is logical SQLite deletion.

## Closure recovery verification

The actual browser disconnect test committed a summary in an isolated database, closed the active tab and confirmed the still-running service kept ownership. After abrupt server termination, a new browser re-onboarded and recovered the committed checkpoint. A separate SQLite write-lock test preserved the earlier checkpoint and resumed writing after the lock was released. [Browser disconnect evidence](../evals/reports/closure-browser-disconnect.json)
