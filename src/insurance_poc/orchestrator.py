"""Deterministic conversation routing and guarded policy response generation."""

import logging
import re
from time import perf_counter

from pydantic import BaseModel

from insurance_poc.conversation import (
    COMMAND_LIST,
    COMMANDS,
    GENERAL,
    POLICY_REFERENCE,
    Intent,
    IntentResult,
    Session,
    fact_fields,
    local_intent,
    references,
)
from insurance_poc.customer import FIELDS, update_profile
from insurance_poc.exceptions import ProviderError
from insurance_poc.guardrails import INJECTION
from insurance_poc.memory import Summary
from insurance_poc.rag.grounding import (
    DISCLAIMER,
    GroundedResult,
    build_context,
    policy_fact,
    render_facts,
    validate_grounded,
)
from insurance_poc.rag.requirements import SearchRequirements, extract_requirements

LOG = logging.getLogger(__name__)
INSUFFICIENT = "The supplied policy evidence cannot answer that question."
WELCOME = (
    "Use synthetic customer details. Please provide your first name, last name, date of birth "
    "(YYYY-MM-DD), phone, email, and country. You can send the fields in one message."
)


class Reply(BaseModel):
    text: str
    customer_turn: str
    intent: Intent
    policy_ids: tuple[str, ...] = ()
    session_ended: bool = False


def _reply(text: str, intent: Intent, ids: tuple[str, ...] = ()) -> Reply:
    return Reply(
        text=text,
        customer_turn=intent.value.replace("_", " ").capitalize(),
        intent=intent,
        policy_ids=ids,
    )


def _policy(text: str, intent: Intent, ids: tuple[str, ...] = ()) -> Reply:
    return _reply(f"{text}\n\n{DISCLAIMER}", intent, ids)


class Orchestrator:
    def __init__(self, settings, model, retriever, repository, documents):
        self.settings = settings
        self.model = model
        self.retriever = retriever
        self.repository = repository
        self.documents = documents
        self.uin_to_id = {doc.metadata["uin"].upper(): doc_id for doc_id, doc in documents.items()}

    def handle(self, text: str, session: Session) -> Reply:
        command = text.strip().casefold().lstrip("/")
        if command == "help":
            return _reply(f"Commands: {COMMAND_LIST}.", Intent.HELP)
        if command == "profile":
            return _reply(session.profile.masked(), Intent.CUSTOMER_PROFILE_QUERY)
        if command == "resume" and session.profile.missing:
            return _reply("Complete onboarding before resuming memory.", Intent.RESUME_MEMORY)
        if session.profile.missing:
            return self._profile(session, text, Intent.CUSTOMER_ONBOARDING)
        intent = self._classify(text, session)
        if intent == Intent.CUSTOMER_PROFILE_UPDATE:
            return self._profile(session, text, intent)
        if intent == Intent.OUT_OF_SCOPE:
            return _reply("I can help explore the supplied synthetic insurance policies.", intent)
        if intent == Intent.GENERAL_INSURANCE_QUESTION:
            fields = fact_fields(text)
            return _policy(" ".join(GENERAL[field] for field in fields), intent)
        if session.profile.country != self.settings.customer.supported_country:
            return _policy("The dataset covers India only, with amounts in INR.", intent)
        if intent in {Intent.NEW_POLICY_SEARCH, Intent.MODIFY_POLICY_SEARCH}:
            return self._search(text, session, intent)
        return self._followup(text, session, intent)

    def _classify(self, text: str, session: Session) -> Intent:
        signal = local_intent(text, session)
        if signal in {Intent.CUSTOMER_PROFILE_UPDATE, Intent.OUT_OF_SCOPE}:
            return signal
        start = perf_counter()
        try:
            result = self.model.structured(
                "Classify the insurance operation from the validated local signal.",
                {
                    "signal": signal.value,
                    "has_displayed_results": bool(session.shown),
                    "deterministic": {"intent": signal.value},
                },
                IntentResult,
            )
            if result.intent == signal:
                return result.intent
            LOG.warning("guardrail category=intent")
        except ProviderError:
            LOG.warning("guardrail category=intent_provider")
        finally:
            LOG.info("intent_classification latency_ms=%.2f", (perf_counter() - start) * 1000)
        return signal

    def _profile(self, session: Session, text: str, intent: Intent) -> Reply:
        invalid = update_profile(session.profile, text, self.settings.customer)
        pending = list(dict.fromkeys(invalid + session.profile.missing))
        if pending:
            labels = ", ".join(FIELDS[key] for key in pending)
            return _reply(
                f"Please provide a valid {labels}. Use YYYY-MM-DD for date of birth.", intent
            )
        suffix = (
            " You can type resume to review saved insurance preferences."
            if self.settings.memory.long_term.enabled
            else ""
        )
        if session.profile.country != self.settings.customer.supported_country:
            return _reply(
                "Profile saved for this session. The training dataset covers India only.", intent
            )
        return _reply(
            f"Profile ready for this session. What insurance would you like to explore?{suffix}",
            intent,
        )

    def _search(self, text: str, session: Session, intent: Intent) -> Reply:
        if re.search(
            r"\b(?:buy|purchase|underwrite|recommend the best|file a claim)\b", text, re.I
        ):
            return _policy(
                "I can explain and compare synthetic policy evidence for education.", intent
            )
        pref = session.requirements if intent == Intent.MODIFY_POLICY_SEARCH else None
        if pref is None and session.historical and intent == Intent.MODIFY_POLICY_SEARCH:
            pref = session.historical.summary.preferences
        start = perf_counter()
        try:
            requirement = extract_requirements(text, pref, self.documents)
        except ValueError:
            LOG.warning("guardrail category=query")
            return _reply(
                "Please clarify the policy type, term, coverage limits or requested sample exclusion.",
                intent,
            )
        if requirement == SearchRequirements():
            return _reply("Which type of insurance would you like to search for?", intent)
        canonical = requirement.model_dump(exclude_none=True)
        try:
            candidate = self.model.structured(
                "Rewrite the query using only the validated policy search constraints.",
                {"constraints": canonical, "deterministic": canonical},
                SearchRequirements,
            )
            if candidate == requirement:
                requirement = candidate
            else:
                LOG.warning("guardrail category=query_rewrite")
        except ProviderError:
            LOG.warning("guardrail category=query_provider")
        LOG.info("query_rewrite latency_ms=%.2f", (perf_counter() - start) * 1000)
        start = perf_counter()
        result = self.retriever.search(requirement)
        LOG.info(
            "retrieval latency_ms=%.2f results=%d relaxed=%s",
            (perf_counter() - start) * 1000,
            len(result.hits),
            bool(result.tolerance),
        )
        session.requirements = requirement
        session.shown, session.selected = (), None
        session.outcome = "no_match"
        session.unresolved = False
        if not result.hits:
            return _policy(
                "No matching policies satisfy the current requirements. You can choose which "
                "requirement to change.",
                intent,
            )
        evidence = [hit.document for hit in result.hits]
        context = self._ground("Find matching policies", session, evidence)
        session.shown = tuple(doc.id for doc in context.documents)
        if not session.shown:
            return _policy(INSUFFICIENT, intent)
        session.outcome = "matches"
        session.selected = session.shown[0] if len(session.shown) == 1 else None
        intro = "These policies match your current search filters. Review their terms below."
        if result.tolerance:
            intro = (
                f"I widened the flexible term by up to {result.tolerance} years. "
                "The policies below satisfy your remaining criteria."
            )
        return _policy(
            intro + "\n\n" + "\n\n".join(render_facts(doc) for doc in context.documents),
            intent,
            session.shown,
        )

    def _followup(self, text: str, session: Session, intent: Intent) -> Reply:
        comparison = intent == Intent.POLICY_COMPARISON
        ids = references(text, session, comparison=comparison, uin_to_id=self.uin_to_id)
        if not ids or (comparison and len(ids) < 2):
            return _policy("Please specify a displayed policy number, document ID or UIN.", intent)
        evidence = self.repository.get_by_ids(list(ids))
        if len(evidence) != len(ids):
            session.unresolved = True
            return _policy("The requested policy is unavailable in the current dataset.", intent)
        fields = () if comparison else fact_fields(text)
        unsupported = re.search(
            r"\b(?:premium|pricing|price|eligible|eligibility|claims? (?:process|status)|"
            r"maternity|tax|rate|bonus|hospital network)\b",
            text,
            re.I,
        )
        if (
            not comparison
            and not fields
            and not POLICY_REFERENCE.fullmatch(
                re.sub(r"^uin\s*:?\s+", "", text.strip(), flags=re.I)
            )
        ) or unsupported:
            session.unresolved = True
            return _policy(INSUFFICIENT, intent)
        operation = "Compare policies" if comparison else "Explain cited facts"
        if fields:
            operation += " for " + ", ".join(fields)
        context = self._ground(operation, session, evidence)
        if len(context.documents) != len(evidence):
            return _policy(INSUFFICIENT, intent)
        session.selected = ids[-1]
        if not session.shown:
            session.shown = ids
        return _policy(
            "\n\n".join(render_facts(doc, fields) for doc in context.documents), intent, ids
        )

    def _ground(self, operation, session, evidence):
        current = session.historical.summary.display() if session.historical else None
        start = perf_counter()
        context = build_context(
            self.settings,
            operation,
            evidence,
            session.requirements,
            session.recent,
            current,
        )
        LOG.info(
            "context_assembly latency_ms=%.2f budget_used=%d",
            (perf_counter() - start) * 1000,
            context.estimated_tokens,
        )
        if not context.documents:
            return context
        payload = {
            **context.payload,
            "deterministic": {
                "facts": [policy_fact(doc).model_dump() for doc in context.documents],
            },
        }
        for attempt in range(self.settings.guardrails.max_correction_attempts + 1):
            try:
                prompt = f"{operation}. Return exact policy facts from evidence."
                if attempt:
                    prompt += " Correct the citations or policy values using the evidence fields."
                result = self.model.structured(
                    prompt,
                    payload,
                    GroundedResult,
                )
                start = perf_counter()
                valid = validate_grounded(result, context.documents)
                LOG.info("output_validation latency_ms=%.2f", (perf_counter() - start) * 1000)
                if valid:
                    break
            except ProviderError:
                pass
            LOG.warning("guardrail category=output correction_attempt=%d", attempt)
        return context

    def summary(self, session: Session) -> Summary:
        previous = session.checkpoint.summary if session.checkpoint else Summary()
        unresolved = ("insufficient_policy_evidence",) if session.unresolved else ()
        expected = Summary(
            preferences=session.requirements or previous.preferences,
            policy_ids=session.shown or (previous.policy_ids if not session.requirements else ()),
            unresolved=unresolved,
            outcome=session.outcome,
        )
        data = expected.model_dump(mode="json")
        payload = {
            "previous": previous.model_dump(mode="json"),
            "new_turns": session.pending,
            "current": data,
            "deterministic": data,
        }
        summary = self.model.structured(
            "Summarize the sanitized insurance turns using only the canonical factual state.",
            payload,
            Summary,
        )
        if summary != expected or any(key not in self.documents for key in summary.policy_ids):
            raise ProviderError("The summary did not match validated session facts.")
        return summary

    def validate_input(self, message: str) -> Reply | None:
        if len(message) > self.settings.context.max_input_characters or INJECTION.search(message):
            LOG.warning("guardrail category=input")
            return _reply(
                "Please send a short insurance question or a supported command.",
                Intent.OUT_OF_SCOPE,
            )
        command = message.strip().casefold().lstrip("/")
        if command in COMMANDS and command in {"help", "profile"}:
            return None
        if not message.strip():
            return _reply(
                "Enter an insurance question or a supported command.", Intent.OUT_OF_SCOPE
            )
        return None
