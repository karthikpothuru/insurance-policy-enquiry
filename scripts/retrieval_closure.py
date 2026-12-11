"""Evaluate real MiniLM retrieval and independent threshold calibration."""

import argparse
import csv
import json
from pathlib import Path
from statistics import mean
from time import perf_counter

from insurance_poc.config import Settings
from insurance_poc.providers.embeddings import create_embedding
from insurance_poc.rag.ingestion import Ingestion
from insurance_poc.rag.requirements import SearchRequirements, extract_requirements
from insurance_poc.retrieval_metrics import aggregate_rankings, rank_metrics, retrieval_gates

ROOT = Path("evals/reports")
SCORE_THRESHOLDS = [i / 100 for i in range(-100, 101)]


def matches(row, judgment):
    if not judgment:
        return False
    for field, expect in judgment.items():
        if field == "min_coverage":
            if int(row["sum_assured_inr"]) < expect:
                return False
        elif field == "max_coverage":
            if int(row["sum_assured_inr"]) > expect:
                return False
        elif str(expect) != row[field]:
            return False
    return True


def timed(call):
    start = perf_counter()
    value = call()
    return value, round(1000 * (perf_counter() - start), 4)


def threshold_metrics(pairs, threshold):
    tp = sum(score >= threshold and label for score, label in pairs)
    fp = sum(score >= threshold and not label for score, label in pairs)
    fn = sum(score < threshold and label for score, label in pairs)
    tn = len(pairs) - tp - fp - fn
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {
        "threshold": threshold,
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "precision": precision,
        "recall": recall,
        "f1": 2 * tp / (2 * tp + fp + fn),
        "false_acceptance_rate": fp / (fp + tn),
        "false_rejection_rate": fn / (tp + fn),
    }


def run(*, calibrate=False):
    fixture = json.loads(Path("evals/retrieval_judgments.json").read_text(encoding="utf-8"))
    settings = Settings()
    if settings.embedding.provider != "huggingface":
        raise RuntimeError("Actual Hugging Face embeddings are required.")
    if settings.retrieval.top_k != 5:
        raise RuntimeError("Phase 1A acceptance requires the approved top-K of five.")
    with settings.dataset.path.open(encoding="utf-8-sig", newline="") as stream:
        manifest = {row["doc_id"]: row for row in csv.DictReader(stream)}
    embedding = create_embedding(settings.embedding)
    retrieval = {}
    calibration = {}
    try:
        for backend in ("chroma", "faiss"):
            settings.vector_store.provider = backend
            service = Ingestion(settings, embedding)
            pairs = {"calibration": [], "heldout": []}
            results = []
            try:
                repository = service.run()
                docs = {doc.id: doc for doc in service.documents}
                for case in fixture["cases"]:
                    expected = {
                        key for key, row in manifest.items() if matches(row, case["relevant"])
                    }
                    partial = {
                        key
                        for key, row in manifest.items()
                        if matches(row, case.get("partial", {}))
                    } - expected
                    if calibrate:
                        reference = embedding.embed_query(case["query"])
                        raw = repository.search(reference, len(docs))
                        pairs[case["split"]].extend(
                            (hit.score, hit.document.id in expected) for hit in raw
                        )
                    rejected = False
                    try:
                        requirements = extract_requirements(case["query"], None, docs)
                        rejected = requirements == SearchRequirements()
                    except ValueError:
                        rejected = True
                    hits, embed_ms, vectors_ms = [], None, None
                    if not rejected:
                        vector, embed_ms = timed(
                            lambda: embedding.embed_query(requirements.semantic_query())
                        )
                        filters = requirements.filters(documents=docs)
                        hits, vectors_ms = timed(
                            lambda: repository.search_with_filters(vector, 5, filters)
                        )
                    actual = [hit.document.id for hit in hits]
                    results.append(
                        {
                            "id": case["id"],
                            "split": case["split"],
                            "ranking": actual,
                            "expected": sorted(expected),
                            "query_embedding_ms": embed_ms,
                            "vector_search_ms": vectors_ms,
                            "hard_constraints": set(actual) <= expected,
                            "filter_correct": len(actual) == min(5, len(expected))
                            and len(set(actual)) == len(actual)
                            and set(actual) <= expected,
                            "no_match_correct": (
                                not actual and not rejected
                                if not expected and case.get("decision") != "reject"
                                else None
                            ),
                            "decision_correct": rejected == (case.get("decision") == "reject"),
                            **rank_metrics(actual, expected, partial),
                        }
                    )
                metrics, counts = aggregate_rankings(results)
                counts["no_match_queries"] = sum(
                    row["no_match_correct"] is not None for row in results
                )
                counts["rejected_zero_relevance_queries"] = (
                    counts["zero_relevant_queries"] - counts["no_match_queries"]
                )
                for key in (
                    "query_embedding_ms",
                    "vector_search_ms",
                    "hard_constraints",
                    "filter_correct",
                    "no_match_correct",
                    "decision_correct",
                ):
                    observations = [entry[key] for entry in results if entry[key] is not None]
                    metrics[key] = mean(observations) if observations else None
                gates = retrieval_gates(metrics, counts)
                retrieval[backend] = {
                    "dataset_fingerprint": service.report.fingerprint,
                    "fixture_version": fixture["version"],
                    "embedding_model": embedding.model,
                    "embedding_dimensions": service.report.dimensions,
                    "top_k": 5,
                    "scenario_count": len(results),
                    "counts": counts,
                    "metrics": metrics,
                    "v1_1_gates": gates,
                    "passed": all(gates.values()),
                    "scenarios": results,
                }
                if not calibrate:
                    continue
                candidates = [threshold_metrics(pairs["calibration"], t) for t in SCORE_THRESHOLDS]
                viable = [
                    r
                    for r in candidates
                    if r["recall"] >= 0.95 and r["false_acceptance_rate"] <= 0.10
                ]
                proposed = max(viable or candidates, key=lambda r: (r["f1"], r["recall"]))
                heldout = threshold_metrics(pairs["heldout"], proposed["threshold"])
                accepted = bool(
                    viable
                    and heldout["recall"] >= 0.95
                    and heldout["false_acceptance_rate"] <= 0.10
                )
                calibration[backend] = {
                    "embedding_provider": embedding.provider,
                    "embedding_model": embedding.model,
                    "dimensions": service.report.dimensions,
                    "vector_store_provider": backend,
                    "dataset_fingerprint": service.report.fingerprint,
                    "calibration_dataset_version": fixture["version"],
                    "score_semantics": "cosine similarity normalized to [-1, 1]",
                    "candidates": candidates,
                    "calibration_candidate": proposed,
                    "heldout": heldout,
                    "threshold": proposed["threshold"] if accepted else None,
                }
            finally:
                service.close()
    finally:
        embedding.close()
    reports = {"real-retrieval-v1.1": retrieval}
    if calibrate:
        reports["relevance-calibration"] = calibration
    for name, details in reports.items():
        (ROOT / f"{name}.json").write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")
    for backend, evidence in retrieval.items():
        print(backend, evidence["metrics"])
    return int(not all(item["passed"] for item in retrieval.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--calibrate", action="store_true", help="Repeat optional diagnostic calibration."
    )
    raise SystemExit(run(calibrate=parser.parse_args().calibrate))
