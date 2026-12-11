# Code walkthrough

## Validate before publishing the policy index

From [rag/ingestion.py](../src/insurance_poc/rag/ingestion.py).

```python
staging.add_documents(docs, vectors)
report.indexed_count = staging.count()
indexed = staging.get_by_ids([doc.id for doc in docs])
if report.indexed_count != len(docs) or indexed != docs:
    raise IngestionError("Index count, policy IDs or stored content did not validate.")
self.repository = staging
self.documents = tuple(indexed)
report.ready = True
```

The service embeds batches of `Document.page_content` before writing the staging index. Fetching every ID after the write checks more than the count. The repository returns the complete documents, which are compared with the source transformations including metadata. Only the verified staging repository becomes available to the application.

## Preserve mandatory constraints through fallback

From [rag/retrieval.py](../src/insurance_poc/rag/retrieval.py).

```python
strict = self._retrieve(vector, requirements, 0)
fallback = self.config.fallback
if strict or not (
    fallback.enabled and requirements.flexible_term and fallback.term_tolerance_years > 0
):
    return SearchResult(strict)
tolerance = fallback.term_tolerance_years
flexible = self._retrieve(vector, requirements, tolerance)
return SearchResult(flexible, tolerance if flexible else 0)
```

The strict operation must first return empty. Only an explicitly flexible term can trigger a second query. `SearchRequirements.filters` applies the original filters again and changes only the term predicate. The orchestrator discloses the widening when it returns results.

## Validate facts from the source

From [rag/grounding.py](../src/insurance_poc/rag/grounding.py).

```python
def validate_grounded(output: GroundedResult, docs: tuple[Document, ...]) -> bool:
    return output.facts == [policy_fact(doc) for doc in docs]
```

Equality checks the exact documented IDs, UINs, numbers and sample exclusions in output order. The final renderer reads the source-backed facts. If the configured LLM fails or supplies invalid fields, the deterministic renderer still uses the verified evidence.

## Reject stale writes after memory deletion

From [memory.py](../src/insurance_poc/memory.py).

```python
def clear(self) -> None:
    with self._write() as db:
        db.execute(
            "UPDATE memory_profiles SET memory_generation=memory_generation+1,"
            "updated_at=CURRENT_TIMESTAMP WHERE memory_id='default'",
        )
        db.execute("DELETE FROM conversation_sessions WHERE memory_id='default'")
```

An immediate SQLite write transaction groups the generation increment and deletion. Foreign-key cascading deletes the summaries. A write already holding an obsolete ticket must pass the current generation, session status, version and checkpoint checks before it can commit.

## Mandatory context before optional evidence

```python
if requirements:
    payload["constraints"] = requirements.model_dump(exclude_none=True)
if size() > budget:
    return Context({}, 0, ())
```

This excerpt from `rag/grounding.py` reserves typed constraints before adding evidence, wording and history. If the mandatory payload cannot fit, the caller receives no evidence context rather than a search with weakened constraints.
