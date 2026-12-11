"""Budget policy evidence and render only validated policy facts."""

import json
from dataclasses import dataclass

from langchain_core.documents import Document
from pydantic import BaseModel, ConfigDict

from insurance_poc.config import Settings
from insurance_poc.conversation import FACT_LABELS
from insurance_poc.guardrails import trusted_source_text
from insurance_poc.rag.requirements import SearchRequirements

DISCLAIMER = "Synthetic insurance training data. For education only."


class PolicyFact(BaseModel):
    model_config = ConfigDict(extra="forbid")
    doc_id: str
    uin: str
    term_years: int
    sum_assured_inr: int
    grace_days: int
    freelook_days: int
    waiting_period_days: int
    sample_exclusion: str

    @property
    def citation(self) -> str:
        return f"[{self.doc_id} | UIN: {self.uin}]"


class GroundedResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    facts: list[PolicyFact]


@dataclass(frozen=True)
class Context:
    payload: dict
    estimated_tokens: int
    documents: tuple[Document, ...]


def tokens(value: str) -> int:
    # Conservatively budget one token per UTF-8 byte without relying on a model-specific tokenizer.
    return len(value.encode("utf-8"))


def policy_fact(doc: Document) -> PolicyFact:
    return PolicyFact.model_validate({key: doc.metadata[key] for key in PolicyFact.model_fields})


def build_context(
    config: Settings,
    operation: str,
    evidence: list[Document],
    requirements: SearchRequirements | None,
    recent: list[str],
    history: str | None,
) -> Context:
    budget = config.context.max_context_tokens - config.llm.max_output_tokens - 400
    payload = {"operation": operation, "evidence": []}
    selected = []

    def size() -> int:
        return tokens(json.dumps(payload, ensure_ascii=False))

    if requirements:
        payload["constraints"] = requirements.model_dump(exclude_none=True)
    if size() > budget:
        return Context({}, 0, ())

    for doc in evidence:
        fact = policy_fact(doc).model_dump()
        insurer = doc.metadata["insurer_name"]
        display = doc.metadata["policy_type_display"]
        if not all(map(trusted_source_text, (insurer, display, fact["sample_exclusion"]))):
            continue
        policy = {"facts": fact, "insurer": insurer, "type": display}
        payload["evidence"].append(policy)
        if size() > budget:
            payload["evidence"].pop()
            break
        selected.append(doc)
    for doc, policy in zip(selected, payload["evidence"], strict=True):
        if trusted_source_text(doc.page_content):
            policy["wording"] = doc.page_content
            if size() > budget:
                policy.pop("wording")
    distinct = list(dict.fromkeys(reversed(recent)))
    for message in distinct:
        if not trusted_source_text(message):
            continue
        payload.setdefault("recent_signals", []).append(message)
        if size() > budget:
            payload["recent_signals"].pop()
            break
    if (
        history
        and trusted_source_text(history)
        and tokens(history) <= config.context.max_memory_tokens
    ):
        payload["historical_preferences"] = history
        if size() > budget:
            payload.pop("historical_preferences")
    return Context(payload, size(), tuple(selected))


def validate_grounded(output: GroundedResult, docs: tuple[Document, ...]) -> bool:
    return output.facts == [policy_fact(doc) for doc in docs]


def render_facts(doc: Document, fields: tuple[str, ...] = ()) -> str:
    fact = policy_fact(doc)
    if not fields:
        fields = (
            "term_years",
            "sum_assured_inr",
            "grace_days",
            "freelook_days",
            "waiting_period_days",
            "sample_exclusion",
        )
    values = {
        "term_years": f"{fact.term_years} years",
        "sum_assured_inr": f"INR {fact.sum_assured_inr:,}",
        "grace_days": f"{fact.grace_days} days",
        "freelook_days": f"{fact.freelook_days} days",
        "waiting_period_days": f"{fact.waiting_period_days} days",
        "sample_exclusion": fact.sample_exclusion,
    }
    return f"**{doc.metadata['insurer_name']}** {fact.citation}\n\n" + "\n".join(
        f"- {FACT_LABELS[key]}: {values[key]}" for key in fields
    )
