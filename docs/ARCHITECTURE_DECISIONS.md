# Architecture decisions

- Keep the policy CSV immutable and hash its original bytes before parsing. Source identities come from the CSV.
- Publish repository readiness only after a complete ID and provenance check. Both vector backends are ephemeral.
- Apply hard filters before ranking. Render policy facts using authoritative metadata.
- Keep identity in a local session. Persist a dedicated allowlisted summary in SQLite.
- Keep provider and presentation code behind common interfaces. Provider switching requires a process restart.

## Closure decisions

- Keep both scores in cosine-similarity space and keep mandatory metadata predicates independent of semantic rank.
- Leave the global score cutoff unset after the held-out threshold test failed. Preserve the five-result cap and report its standard-recall ceiling.
- Reuse identical validated model requests only in the full verification campaign. Fresh repeats and performance measure actual new requests.
