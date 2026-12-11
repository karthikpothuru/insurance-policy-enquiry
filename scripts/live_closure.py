"""Run the golden cases using real providers under one shared HTTP request cap."""

import argparse
import csv
import json
import logging
import os
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from insurance_poc.bootstrap import initialize_application
from insurance_poc.config import Settings
from insurance_poc.evaluation import PRIVATE, RANKED, THRESHOLDS, EvaluationLog, _run_case
from insurance_poc.providers.embeddings import create_embedding
from insurance_poc.providers.gemini_budget import GeminiBudget
from insurance_poc.providers.llm import create_llm


class ReuseEmbedding:
    def __init__(self, underlying):
        self.model = underlying.model
        self.provider = underlying.provider
        self.underlying = underlying
        self.batches = {}
        self.queries = {}

    def embed_query(self, text):
        if text not in self.queries:
            self.queries[text] = self.underlying.embed_query(text)
        return self.queries[text]

    def embed_documents(self, texts):
        key = tuple(texts)
        if key not in self.batches:
            self.batches[key] = self.underlying.embed_documents(texts)
        return self.batches[key]

    def close(self):
        pass


class ReuseModel:
    """Reuse only identical validated requests in the shared-budget campaign."""

    def __init__(self, underlying):
        self.underlying = underlying
        self.provider = underlying.provider
        self.model_name = underlying.model_name
        self.results = {}
        self.replays = 0

    def structured(self, task, payload, schema):
        canonical = {k: v for k, v in payload.items() if k != "deterministic"}
        key = (task, schema, json.dumps(canonical, sort_keys=True))
        if key in self.results:
            self.replays += 1
            return self.results[key]
        result = self.underlying.structured(task, payload, schema)
        self.results[key] = result
        return result

    def close(self):
        pass


def execute(settings, model, embedding, budget, cases, backend, cutoff, results, *, replay=True):
    config = settings.model_copy(deep=True)
    config.vector_store.provider = backend
    with config.dataset.path.open(encoding="utf-8-sig", newline="") as source:
        manifest = {row["doc_id"]: row for row in csv.DictReader(source)}
    logger = logging.getLogger("insurance_poc")
    capture = EvaluationLog()
    logger.addHandler(capture)
    try:
        for case in cases:
            used = budget.used()
            if used >= cutoff:
                break
            if not replay:
                model.results.clear()
            replays = model.replays
            capture.messages.clear()
            start = perf_counter()
            with TemporaryDirectory(prefix="live-eval-", dir=".uv-cache") as temp:
                config.memory.long_term.database_path = Path(temp) / "isolated.db"

                def boot():
                    return initialize_application(config, model=model, embedding=embedding)

                checks = _run_case(case, config, manifest, start_application=boot)
            leaked = any(fragment in " ".join(capture.messages).casefold() for fragment in PRIVATE)
            checks["zero_pii_leaks"].append(not leaked)
            result = {
                "scenario": case["id"],
                "backend": backend,
                "milliseconds": round(1000 * (perf_counter() - start), 2),
                "gemini_requests": budget.used() - used,
                "reused_outputs": model.replays - replays,
                "model_guardrails": [
                    msg
                    for msg in capture.messages
                    if msg.startswith(
                        (
                            "guardrail category=output",
                            "guardrail category=intent",
                            "guardrail category=query_rewrite",
                            "guardrail category=memory",
                        )
                    )
                ],
                "checks": dict(checks),
            }
            results.append(result)
    finally:
        logger.removeHandler(capture)


def summarize(results, target, *, full=True):
    checks = defaultdict(list)
    failures = []
    for item in results:
        for name, values in item["checks"].items():
            checks[name].extend(values)
        failed = [
            name
            for name, values in item["checks"].items()
            if name not in RANKED and not all(values)
        ]
        if failed:
            failures.append({"id": item["scenario"], "backend": item["backend"], "checks": failed})
    metrics = {key: sum(values) / len(values) for key, values in checks.items() if values}
    missed = {
        key: {"observed": metrics.get(key), "target": threshold}
        for key, threshold in THRESHOLDS.items()
        if (full or key in metrics) and metrics.get(key, -1) < threshold
    }
    return {
        "executions": len(results),
        "planned": target,
        "metrics": metrics,
        "metric_threshold_misses": missed,
        "failed_scenarios": failures,
        "passed": len(results) == target and not missed and not failures,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cutoff",
        type=int,
        required=True,
        help="Stop launching new scenarios at this shared ledger count.",
    )
    parser.add_argument(
        "--repeat-case",
        action="append",
        default=[],
        help="Re-execute the named cases twice per backend without response replay.",
    )
    args = parser.parse_args()
    if os.getenv("INSURANCE_ALLOW_CLOUD") != "1":
        parser.error("Live evaluation requires explicit cloud authorization.")
    budget = GeminiBudget.configured()
    if budget is None or not 1 <= args.cutoff <= budget.limit:
        parser.error("Configure a shared Gemini budget and a valid cutoff.")
    settings = Settings()
    if settings.llm.provider != "gemini" or settings.embedding.provider != "huggingface":
        parser.error("This campaign requires Gemini and Hugging Face.")
    cases = json.loads(settings.evaluation.dataset_path.read_text(encoding="utf-8"))
    if args.repeat_case:
        selected = [case for case in cases if case["id"] in args.repeat_case]
        if len(selected) != len(set(args.repeat_case)):
            parser.error("Unknown golden scenario ID.")
        cases = selected * 2
    results = []
    start = budget.used()
    try:
        embedding = create_embedding(settings.embedding)
        try:
            model = create_llm(settings)
            try:
                cached_model = ReuseModel(model)
                cached_embedding = ReuseEmbedding(embedding)
                for backend in ("chroma", "faiss"):
                    execute(
                        settings,
                        cached_model,
                        cached_embedding,
                        budget,
                        cases,
                        backend,
                        args.cutoff,
                        results,
                        replay=not args.repeat_case,
                    )
            finally:
                model.close()
        finally:
            embedding.close()
    finally:
        report = {
            "mode": (
                "live Gemini with uncached scenario repeats"
                if args.repeat_case
                else "live Gemini and real embeddings, identical validated request replay"
            ),
            "llm": settings.llm.model,
            "embedding": settings.embedding.model,
            "gemini_calls": budget.used() - start,
            "budget_limit": budget.limit,
            "ledger_at_end": budget.used(),
            "replayed_calls": sum(item["reused_outputs"] for item in results),
            **summarize(results, 2 * len(cases), full=not args.repeat_case),
            "results": results,
        }
        name = "closure-live-repeats.json" if args.repeat_case else "closure-live-golden.json"
        Path("evals/reports", name).write_text(
            json.dumps(report, indent=2) + "\n",
            encoding="utf-8",
        )
        print(
            f"{report['executions']}/{report['planned']} live scenarios; "
            f"{report['gemini_calls']} Gemini requests; "
            f"{len(report['failed_scenarios'])} failed scenarios."
        )
    return int(not report["passed"])


if __name__ == "__main__":
    raise SystemExit(main())
