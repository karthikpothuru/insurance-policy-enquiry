"""Exercise the changed exclusion guard through the authorized Gemini transport."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from insurance_poc.bootstrap import initialize_application
from insurance_poc.config import Settings
from insurance_poc.evaluation import PROFILE
from insurance_poc.providers.gemini_budget import GeminiBudget
from insurance_poc.ui.cli import chat


def run():
    gate = GeminiBudget.configured()
    settings = Settings()
    if (
        os.getenv("INSURANCE_ALLOW_CLOUD") != "1"
        or gate is None
        or settings.llm.provider != "gemini"
        or settings.llm.model != "gemini-3.5-flash-lite"
        or settings.embedding.provider != "huggingface"
        or settings.embedding.model != "sentence-transformers/all-MiniLM-L6-v2"
    ):
        raise RuntimeError("Configure the authorized Gemini/MiniLM settings and existing ledger.")
    start = gate.used()
    if gate.limit != 250 or gate.limit - start < 5:
        raise RuntimeError("The prior live campaign does not have enough authorized requests.")

    checks = {}
    try:
        with TemporaryDirectory(prefix="fc-live-exclusion-", dir=".uv-cache") as temporary:
            settings.memory.long_term.database_path = Path(temporary) / "isolated.db"
            app = initialize_application(settings)
            try:
                inputs = iter(
                    [
                        PROFILE,
                        "Find a term life policy with an exclusion for volcanic ash damage",
                        "Find pure term from Ironwood Heritage Cover for 10 years"
                        " with exclusion self-inflicted harm within the first 12 policy months",
                        "reset",
                        "exit",
                    ]
                )
                output = []
                chat(app, read=lambda _: next(inputs), write=output.append)
                _, onboarding, rejected, accepted, _, exited = output
                checks["local_onboarding_and_exit"] = (
                    "Profile ready" in onboarding and "Session ended." in exited
                )
                checks["unverified_exclusion_clarified_without_citations"] = (
                    "| UIN:" not in rejected and "requested sample exclusion" in rejected
                )
                checks["known_exclusion_with_authoritative_citation"] = (
                    accepted.count("| UIN:") == 1
                    and "[IHC-PURE-101 | UIN: IHC704N64V01]" in accepted
                    and "self-inflicted harm within the first 12 policy months" in accepted
                )
                checks["actual_dimensions_384"] = app.ingestion.report.dimensions == 384
            finally:
                app.close_application()
    finally:
        used = gate.used()
        passed = len(checks) == 4 and all(checks.values())
        report = {
            "passed": passed,
            "checks": checks,
            "model": settings.llm.model,
            "embedding_model": settings.embedding.model,
            "vector_store": settings.vector_store.provider,
            "ledger_before": start,
            "ledger_after": used,
            "new_requests": used - start,
            "remaining_requests": gate.limit - used,
        }
        Path("evals/reports/fc-live-exclusion-v1.1.json").write_text(
            json.dumps(report, indent=2) + "\n",
            encoding="utf-8",
        )
        print(json.dumps(report))
    return int(not passed)


if __name__ == "__main__":
    raise SystemExit(run())
