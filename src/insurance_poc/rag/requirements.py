"""Convert local input to a bounded insurance query and typed filters."""

import re
from decimal import Decimal
from typing import Literal

from langchain_core.documents import Document
from pydantic import BaseModel, ConfigDict, Field, model_validator

from insurance_poc.providers.vector_store import Filter
from insurance_poc.rag.dataset import HEALTH, LIFE, TYPE_CATEGORY

ALIASES = {
    "pure_term": ("pure term", "term life", "term policy", "term insurance", "term cover"),
    "endowment": ("endowment",),
    "whole_life": ("whole life",),
    "ulip": ("ulip", "unit linked"),
    "money_back": ("money back",),
    "health_indemnity": ("health indemnity", "health insurance", "medical insurance"),
    "critical_illness": ("critical illness",),
    "personal_accident": ("personal accident",),
}
OP = r"(?:(at least|minimum(?: of)?|at most|maximum(?: of)?|up to|exact(?:ly)?|around|about|approximately)\s+)?"
TERM = re.compile(r"(?<![\w.,])" + OP + r"(\d{1,3})\s*[- ]?\s*(?:years?|yrs?)\b")
AMOUNT = re.compile(
    OP + r"(cover(?:age)?(?:\s+of)?\s+|sum assured(?:\s+of)?\s+)?"
    r"(?:(inr|₹|rs\.?)[ ]*)?(\d+(?:,\d+)*(?:\.\d+)?)\s*(crores?|lakhs?|lac|lacs)?"
)
DAY_PERIODS = {
    "grace_days": r"grace(?:\s+period)?",
    "waiting_period_days": r"(?:initial\s+)?waiting(?:\s+period)?",
    "freelook_days": r"free[- ]?look(?:\s+period)?",
}
DAY_COUNT = r"(\d{1,3})\s*-?\s*days?\b"


class SearchRequirements(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    policy_type: str | None = None
    category_group: Literal["Life Insurance", "General / Health Insurance"] | None = None
    term: int | None = Field(None, gt=0, le=120)
    term_operator: Literal["eq", "gte", "lte"] = "eq"
    flexible_term: bool = False
    min_coverage: int | None = Field(None, gt=0, le=10**12)
    max_coverage: int | None = Field(None, gt=0, le=10**12)
    insurer_code: str | None = Field(None, pattern=r"^[A-Z]{3}$")
    grace_days: int | None = Field(None, ge=0, le=1000)
    grace_days_operator: Literal["gte", "lte"] | None = None
    waiting_period_days: int | None = Field(None, ge=0, le=1000)
    waiting_period_days_operator: Literal["gte", "lte"] | None = None
    freelook_days: int | None = Field(None, ge=0, le=1000)
    freelook_days_operator: Literal["gte", "lte"] | None = None
    exclusion_id: str | None = Field(None, pattern=r"^[A-Z]{3}-[A-Z]{4}-[0-9]{3}$")

    @model_validator(mode="after")
    def coherent(self):
        if self.policy_type is not None and (
            self.policy_type not in TYPE_CATEGORY
            or TYPE_CATEGORY[self.policy_type] != self.category_group
        ):
            raise ValueError("Policy type does not match the insurance category.")
        if (
            self.min_coverage is not None
            and self.max_coverage is not None
            and self.min_coverage > self.max_coverage
        ):
            raise ValueError("Minimum coverage exceeds maximum coverage.")
        for field in DAY_PERIODS:
            if getattr(self, f"{field}_operator") and getattr(self, field) is None:
                raise ValueError("A period bound requires a number of days.")
        return self

    def semantic_query(self) -> str:
        parts = [self.policy_type.replace("_", " ") if self.policy_type else "insurance policy"]
        for key, value in self.model_dump(exclude_none=True).items():
            if key not in {"policy_type", "term_operator", "flexible_term"}:
                parts.append(f"{key.replace('_', ' ')} {value}")
        return " ".join(parts)

    def filters(self, tolerance: int = 0, documents=None) -> tuple[Filter, ...]:
        terms = []
        for attr, field, op in (
            ("policy_type", "policy_type", "eq"),
            ("category_group", "category_group", "eq"),
            ("min_coverage", "sum_assured_inr", "gte"),
            ("max_coverage", "sum_assured_inr", "lte"),
            ("insurer_code", "insurer_code", "eq"),
        ):
            if (value := getattr(self, attr)) is not None:
                terms.append(Filter(field=field, operator=op, value=value))
        for field in DAY_PERIODS:
            if (value := getattr(self, field)) is not None:
                terms.append(
                    Filter(
                        field=field,
                        operator=getattr(self, f"{field}_operator") or "eq",
                        value=value,
                    )
                )
        if self.exclusion_id:
            document = (documents or {}).get(self.exclusion_id)
            if document is None:
                terms.append(Filter(field="doc_id", value=self.exclusion_id))
            else:
                terms.append(
                    Filter(field="sample_exclusion", value=document.metadata["sample_exclusion"])
                )
        if self.term is not None:
            if tolerance and self.flexible_term:
                terms.extend(
                    (
                        Filter(
                            field="term_years", operator="gte", value=max(1, self.term - tolerance)
                        ),
                        Filter(field="term_years", operator="lte", value=self.term + tolerance),
                    )
                )
            else:
                terms.append(
                    Filter(field="term_years", operator=self.term_operator, value=self.term)
                )
        return tuple(terms)


def _operator(prefix: str | None):
    if prefix and prefix.startswith(("at least", "minimum")):
        return "gte"
    if prefix and prefix.startswith(("at most", "maximum", "up to")):
        return "lte"
    return "eq"


def _coverage(text: str):
    bounds = {}
    for match in AMOUNT.finditer(text):
        prefix, marked, currency, digits, unit = match.groups()
        marker = re.match(r"\s*(?:of\s+)?(?:cover(?:age)?|sum assured)\b", text[match.end() :])
        context = re.search(
            r"(?:cover(?:age)?(?:\s+(?:of|to|is))?|sum assured)\s*$", text[: match.start()]
        )
        suffix = text[match.end() :]
        if re.match(r"\s*-?\s*(?:years?|yrs?|days?)\b", suffix):
            if marked or currency or unit or context:
                raise ValueError("An insurance amount must use a currency unit.")
            continue
        currency = currency or re.match(r"\s*rupees?\b", suffix)
        if not (marked or currency or unit or marker or context):
            continue
        if (
            match.end() < len(text)
            and text[match.end()].isalnum()
            and not text[match.end() - 1].isspace()
        ):
            continue
        multiplier = 10**7 if unit and unit.startswith("crore") else 10**5 if unit else 1
        amount = Decimal(digits.replace(",", "")) * multiplier
        if amount != amount.to_integral_value():
            raise ValueError("Coverage must be in whole INR.")
        amount = int(amount)
        if prefix in {"around", "about", "approximately"}:
            fields = {"min_coverage": amount * 9 // 10, "max_coverage": (amount * 11 + 9) // 10}
        elif prefix and prefix.startswith("exact"):
            fields = {"min_coverage": amount, "max_coverage": amount}
        elif _operator(prefix) == "lte":
            fields = {"max_coverage": amount}
        else:
            fields = {"min_coverage": amount}
        if any(key in bounds and bounds[key] != value for key, value in fields.items()):
            raise ValueError("The request specifies conflicting coverage amounts.")
        bounds.update(fields)
    return bounds


def _period_constraints(text: str) -> dict:
    constraints = {}
    for field, label in DAY_PERIODS.items():
        leading = re.findall(rf"\b{OP}{label}\s+(?:(?:of|is|to|must be)\s+)?{OP}{DAY_COUNT}", text)
        if any(first and second and first != second for first, second, _ in leading):
            raise ValueError("Please specify one operator per policy period.")
        found = {(first or second, int(days)) for first, second, days in leading}
        found.update(
            (prefix, int(days))
            for prefix, days in re.findall(rf"(?<![\w.,]){OP}{DAY_COUNT}\s+{label}\b", text)
        )
        if not found:
            continue
        if len(found) != 1:
            raise ValueError("Please specify one day constraint per policy period.")
        prefix, days = found.pop()
        if prefix in {"around", "about", "approximately"}:
            raise ValueError("Please specify an exact, minimum or maximum number of days.")
        operator = _operator(prefix)
        constraints[field] = days
        constraints[f"{field}_operator"] = None if operator == "eq" else operator
    return constraints


def extract_requirements(
    text: str,
    previous: SearchRequirements | None,
    docs: dict[str, Document],
) -> SearchRequirements:
    text = text.casefold().replace("_", " ").replace("–", "-")
    text = re.sub(r"\b(?:not|no)\s+less than\b", "at least", text)
    text = re.sub(r"\b(?:not|no)\s+more than\b", "at most", text)
    if re.search(r"\b(?:not|except|excluding)\s+(?:an?\s+)?(?:\d|inr\b|₹|rs\b|exact|around)", text):
        raise ValueError("Please express the excluded number as a minimum, maximum or exact value.")
    if re.search(r"\b(?:between|either|less than|more than|over|under)\s+\d", text):
        raise ValueError("Please specify one unambiguous numeric operator.")
    search_text = re.sub(r"(?<=\w)-(?=[a-z])", " ", text)
    matches = [
        kind
        for kind, aliases in ALIASES.items()
        if any(re.search(rf"\b{re.escape(alias)}\b", search_text) for alias in aliases)
    ]
    if len(matches) > 1:
        raise ValueError("Please choose one policy type for the search.")
    kind = next(iter(matches), None)
    category = TYPE_CATEGORY.get(kind)
    if category is None:
        if re.search(r"\bhealth\b|\bgeneral insurance\b", search_text):
            category = HEALTH
        elif re.search(r"\blife insurance\b", search_text):
            category = LIFE
    data = previous.model_dump() if previous else {}
    if category and category != data.get("category_group"):
        data = {"category_group": category}
    if kind:
        data["policy_type"] = kind
    terms = list(TERM.finditer(text))
    if len(terms) > 1:
        raise ValueError("Please specify a single term constraint.")
    if terms:
        match = terms[0]
        prefix, term = match.groups()
        data.update(
            term=int(term),
            term_operator=_operator(prefix),
            flexible_term=prefix in {"approximately", "about", "around"},
        )
    coverage = _coverage(text)
    if not coverage and re.search(
        r"\b\d+(?:\.\d+)?\s*k\b|\b(?:minimum|maximum|exactly|around)\s+\d+\s*$", text
    ):
        raise ValueError("Please identify the unit and field for the numeric value.")
    data.update(coverage)
    insurers = {
        (doc.metadata["insurer_code"], doc.metadata["insurer_name"].casefold())
        for doc in docs.values()
    }
    matched_insurers = {
        code
        for code, name in insurers
        if name in text or re.search(rf"\binsurer\s+{code.casefold()}\b", text)
    }
    if len(matched_insurers) > 1:
        raise ValueError("Please choose one insurer for the search.")
    if matched_insurers:
        data["insurer_code"] = matched_insurers.pop()
    data.update(_period_constraints(text))
    if re.search(r"\bexclusions?\b", text):
        exclusions = {}
        for key, doc in sorted(docs.items()):
            wording = doc.metadata["sample_exclusion"].casefold()
            if wording in text:
                exclusions.setdefault(wording, key)
        negated = re.search(
            r"\b(?:no|without)\s+(?:any\s+|an?\s+)?exclusions?\b"
            r"|\bexclusions?\s+(?:must\s+)?(?:not|cannot)\b",
            text,
        )
        if len(exclusions) != 1 or negated:
            raise ValueError("Please specify one sample exclusion as recorded in the catalog.")
        data["exclusion_id"] = next(iter(exclusions.values()))
    return SearchRequirements.model_validate(data)
