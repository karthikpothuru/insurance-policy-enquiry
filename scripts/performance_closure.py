"""Run repeated local and authorized live measurements using application paths."""

import json
import logging
import os
import platform
import re
from collections import defaultdict
from pathlib import Path
from statistics import mean, median, quantiles
from tempfile import TemporaryDirectory
from time import perf_counter

from insurance_poc.application_service import Message
from insurance_poc.bootstrap import initialize_application
from insurance_poc.config import Settings
from insurance_poc.evaluation import PROFILE
from insurance_poc.memory import Checkpoint, Summary
from insurance_poc.providers.embeddings import OfflineEmbedding, create_embedding
from insurance_poc.providers.gemini_budget import GeminiBudget
from insurance_poc.providers.llm import OfflineLLM, create_llm
from insurance_poc.rag.requirements import extract_requirements

QUERY = "Find a 40-year pure term policy with minimum 1 crore coverage"
IDS = {"SSI-PURE-102", "VCA-PURE-110"}
METRICS = re.compile(r"^(\w+)(?: provider=\w+)? latency_ms=(\d+(?:\.\d+)?)")
TARGETS = {
    "ingestion": 5000,
    "semantic_retrieval": 500,
    "ordinary_turn": 4000,
    "sqlite_read": 100,
    "sqlite_write": 200,
}


class Borrowed:
    def __init__(self, provider):
        self.provider_instance = provider

    def __getattr__(self, name):
        return getattr(self.provider_instance, name)

    def close(self):
        pass


class Timings(logging.Handler):
    def __init__(self):
        super().__init__()
        self.samples = defaultdict(list)
        self.failures = defaultdict(int)
        self.timeouts = defaultdict(int)
        self.active = False

    def emit(self, record):
        if not self.active:
            return
        msg = record.getMessage()
        if match := METRICS.search(msg):
            key, ms = match.groups()
            self.samples[key].append(float(ms))
        elif msg.startswith(("guardrail category=", "application_error category=")):
            self.failures[msg.split()[1]] += 1

    def measure(self, name, call):
        start = perf_counter()
        try:
            result = call()
        except Exception as error:
            self.failures[name] += 1
            self.timeouts[name] += int(
                "timeout" in str(error).casefold() or "timed out" in str(error).casefold()
            )
            raise
        self.samples[name].append((perf_counter() - start) * 1000)
        return result

    def report(self):
        report = {}
        for name, values in self.samples.items():
            p95 = quantiles(values, n=20, method="inclusive")[18] if len(values) >= 20 else None
            target = TARGETS.get(name)
            observed = p95 if p95 is not None else max(values)
            report[name] = {
                "n": len(values),
                "min_ms": round(min(values), 3),
                "max_ms": round(max(values), 3),
                "mean_ms": round(mean(values), 3),
                "median_ms": round(median(values), 3),
                "p95_ms": round(p95, 3) if p95 is not None else None,
                "failures": self.failures[name],
                "timeouts": self.timeouts[name],
                "target_ms": target,
                "target_passed": observed <= target if target is not None else None,
            }
        return report


def run_pair(settings, live, backend):
    timings = Timings()
    logger = logging.getLogger("insurance_poc")
    logger.addHandler(timings)
    logger.propagate = False
    settings = settings.model_copy(deep=True)
    settings.vector_store.provider = backend
    settings.observability.log_level = "INFO"
    settings.memory.summarization.trigger_turn_count = 5
    ordinary_batches = 2 if live else 10
    with TemporaryDirectory(prefix="closure-bench-", dir=".uv-cache") as tmp:
        settings.memory.long_term.database_path = Path(tmp) / "isolated.db"
        cold_start = perf_counter()
        embedding = timings.measure(
            "embedding_provider_initialization",
            lambda: create_embedding(settings.embedding) if live else OfflineEmbedding(),
        )
        try:
            model = timings.measure(
                "llm_provider_initialization",
                lambda: create_llm(settings) if live else OfflineLLM(),
            )
            try:

                def boot():
                    return initialize_application(
                        settings, model=Borrowed(model), embedding=Borrowed(embedding)
                    )

                app = boot()
                timings.samples["cold_application_startup"].append(
                    (perf_counter() - cold_start) * 1000
                )
                app.close_application()
                for _ in range(30):
                    app = timings.measure("warm_application_startup", boot)
                    for label, field in (
                        ("dataset_validation", "validation_seconds"),
                        ("document_embedding", "embedding_seconds"),
                        ("index_population_and_readback", "indexing_seconds"),
                        ("ingestion", "total_seconds"),
                    ):
                        timings.samples[label].append(getattr(app.ingestion.report, field) * 1000)
                    app.close_application()
                app = boot()
                try:
                    sid = app.create_session()
                    app.process_message(Message(session_id=sid, text=PROFILE))
                    req = extract_requirements(QUERY, None, app.orchestrator.documents)
                    app.orchestrator.retriever.search(req)
                    timings.active = True
                    for _ in range(30):
                        selected = timings.measure(
                            "semantic_retrieval", lambda: app.orchestrator.retriever.search(req)
                        )
                        assert {r.document.id for r in selected.hits} == IDS
                    for _ in range(ordinary_batches):
                        for n in range(5):
                            kind = "summary_turn" if n == 4 else "ordinary_turn"
                            reply = timings.measure(
                                kind,
                                lambda: app.process_message(Message(session_id=sid, text=QUERY)),
                            )
                            if set(reply.policy_ids) != IDS:
                                timings.failures[kind] += 1
                            if n == 4 and (
                                app.session.checkpoint is None
                                or app.session.checkpoint.turn != app.session.turns
                            ):
                                timings.failures[kind] += 1
                    app.end_session(sid)
                    ticket = app.memory.start()
                    for n in range(1, 31):
                        checkpoint = Checkpoint(
                            Summary(preferences=req), n, n, app.ingestion.report.fingerprint
                        )
                        assert timings.measure(
                            "sqlite_write", lambda: app.memory.save(ticket, checkpoint)
                        )
                        assert (
                            timings.measure("sqlite_read", lambda: app.memory.latest(""))
                            == checkpoint
                        )
                    app.memory.end(ticket)
                    fingerprint = app.ingestion.report.fingerprint
                    dimensions = app.ingestion.report.dimensions
                finally:
                    timings.active = False
                    app.close_application()
            finally:
                model.close()
        finally:
            embedding.close()
            logger.removeHandler(timings)
    return {
        "dataset_fingerprint": fingerprint,
        "documents": 60,
        "vector": backend,
        "embedding_provider": embedding.provider,
        "embedding_model": embedding.model,
        "embedding_dimensions": dimensions,
        "llm_provider": model.provider,
        "llm_model": model.model_name,
        "metrics": timings.report(),
        "guardrail_or_operation_events": dict(timings.failures),
    }


def main():
    budget = GeminiBudget.configured()
    live = bool(budget and os.getenv("INSURANCE_ALLOW_CLOUD") == "1")
    settings = Settings()
    if live and (settings.llm.provider != "gemini" or settings.embedding.provider != "huggingface"):
        raise SystemExit("This authorized performance campaign requires Gemini and Hugging Face.")
    start = budget.used() if live else None
    report = {
        "os": platform.platform(),
        "python": platform.python_version(),
        "cpu": platform.processor(),
        "embedding_device": "CPU for fixture; auto for live recorded by host",
        "warm_up": "one complete boot then one unmeasured retrieval per backend",
        "cold_start_note": "first initialization per backend in this process with model weights already cached",
        "configurations": {},
    }
    try:
        for mode in (False, True) if live else (False,):
            for backend in ("chroma", "faiss"):
                if mode and budget.limit - budget.used() < 36:
                    report[f"live_{backend}_skipped"] = "Insufficient remaining request budget."
                    continue
                key = f"{'live' if mode else 'offline'}_{backend}"
                print(f"Benchmarking {key}", flush=True)
                report["configurations"][key] = run_pair(settings, mode, backend)
    finally:
        report["gemini_requests"] = budget.used() - start if live else 0
        Path("evals/reports/performance-benchmark.json").write_text(
            json.dumps(report, indent=2) + "\n",
            encoding="utf-8",
        )


if __name__ == "__main__":
    main()
