"""Local-only extraction and validation of conversational identity fields."""

import re
import unicodedata
from datetime import date

from pydantic import BaseModel

from insurance_poc.config import Customer
from insurance_poc.guardrails import DOB, EMAIL, PHONE

FIELDS = {
    "first_name": "first name",
    "last_name": "last name",
    "dob": "date of birth",
    "phone": "phone number",
    "email": "email address",
    "country": "country",
}
COUNTRIES = {"india": "India", "in": "India", "usa": "United States", "uk": "United Kingdom"}


class CustomerFields(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    dob: date | None = None
    phone: str | None = None
    email: str | None = None
    country: str | None = None

    @property
    def age(self) -> int | None:
        if self.dob is None:
            return None
        today = date.today()
        return (
            today.year - self.dob.year - ((today.month, today.day) < (self.dob.month, self.dob.day))
        )

    @property
    def missing(self) -> list[str]:
        return [key for key in FIELDS if getattr(self, key) is None]

    def masked(self) -> str:
        def mask(value):
            return value[0] + "***" if value else "pending"

        return (
            f"Profile · {mask(self.first_name)} {mask(self.last_name)} · "
            f"email {mask(self.email)} · phone {'***' if self.phone else 'pending'} · "
            f"date of birth {'***' if self.dob else 'pending'} · "
            f"country {'provided' if self.country else 'pending'}."
        )


def _name(value: str) -> bool:
    return sum(char.isalpha() for char in value) >= 2 and all(
        char.isalpha() or unicodedata.category(char).startswith("M") or char in "'’- "
        for char in value
    )


def _country(value: str) -> str | None:
    import pycountry

    known = COUNTRIES.get(value.casefold())
    if known:
        return known
    try:
        return pycountry.countries.lookup(value).name
    except LookupError:
        return None


def update_profile(profile: CustomerFields, text: str, config: Customer) -> list[str]:
    candidates = {}
    labels = "|".join((*FIELDS.values(), "dob", "phone", "email"))
    for match in re.finditer(
        rf"\b({labels})\s*(?:[:=]|\bis\b|\bto\b)\s*(.*?)(?=\s*(?:[,;\n]|"
        rf"\b(?:and\s+)?(?:{labels})\s*(?:[:=]|\bis\b|\bto\b))|$)",
        text,
        re.I,
    ):
        key = {
            **{label: key for key, label in FIELDS.items()},
            "phone": "phone",
            "email": "email",
            "dob": "dob",
        }[match[1].lower()]
        candidates[key] = match[2].strip().rstrip(".")
    identity = re.search(
        r"\b(?:my name is|I am|I'm)\s+([^,.;\d]+?)(?=\s+(?:from|born|and|my)\b|[,.;]|$)",
        text,
        re.I,
    )
    if identity and len(parts := identity[1].split()) >= 2:
        candidates.setdefault("first_name", parts[0])
        candidates.setdefault("last_name", " ".join(parts[1:]))
    country = re.search(
        r"\b(?:from|live in|based in)\s+([^,;.\d]+?)(?=\s+(?:and|my|born)\b|[,;.]|$)", text, re.I
    )
    if country:
        candidates.setdefault("country", country[1].strip())
    remainder = DOB.sub("", EMAIL.sub("", text))
    for key, pattern, source in (
        ("dob", DOB, text),
        ("email", EMAIL, text),
        ("phone", PHONE, remainder),
    ):
        match = pattern.search(source)
        if match:
            candidates.setdefault(key, match[0])
    missing = profile.missing
    if not candidates and missing:
        key = missing[0]
        if key in {"first_name", "last_name", "country"}:
            candidates[key] = text.strip()
    invalid = []
    for key, raw in candidates.items():
        value = _parse(key, raw)
        if value is None:
            invalid.append(key)
            continue
        if key == "dob":
            age = CustomerFields(dob=value).age
            if not config.minimum_age <= age <= config.maximum_age:
                invalid.append(key)
                continue
        setattr(profile, key, value)
    return invalid


def _parse(key, value):
    if key in {"first_name", "last_name"}:
        return value if _name(value) else None
    if key == "country":
        return _country(value)
    if key == "email":
        return value if EMAIL.fullmatch(value) else None
    if key == "phone":
        compact = value.replace(" ", "").replace("-", "")
        return compact if re.fullmatch(r"\+?\d{10,15}", compact) else None
    try:
        parts = value.replace("/", "-").split("-")
        canonical = value.replace("/", "-") if len(parts[0]) == 4 else "-".join(reversed(parts))
        return date.fromisoformat(canonical)
    except ValueError:
        return None
