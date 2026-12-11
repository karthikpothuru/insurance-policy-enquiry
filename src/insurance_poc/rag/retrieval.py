"""Search strictly, then relax only an explicitly flexible term."""

from dataclasses import dataclass
import logging
from time import perf_counter

from insurance_poc.config import Retrieval
from insurance_poc.providers.embeddings import EmbeddingProvider
from insurance_poc.providers.vector_store import Hit, VectorRepository
from insurance_poc.rag.requirements import SearchRequirements

LOG = logging.getLogger(__name__)


@dataclass(frozen=True)
class SearchResult:
    hits: list[Hit]
    tolerance: int = 0


class Retriever:
    def __init__(
        self,
        repository: VectorRepository,
        embedding: EmbeddingProvider,
        documents: dict,
        config: Retrieval,
    ):
        self.repository = repository
        self.embedding = embedding
        self.documents = documents
        self.config = config

    def search(self, requirements: SearchRequirements) -> SearchResult:
        start = perf_counter()
        vector = self.embedding.embed_query(requirements.semantic_query())
        LOG.info("query_embedding latency_ms=%.2f", (perf_counter() - start) * 1000)
        strict = self._retrieve(vector, requirements, 0)
        fallback = self.config.fallback
        if strict or not (
            fallback.enabled and requirements.flexible_term and fallback.term_tolerance_years > 0
        ):
            return SearchResult(strict)
        tolerance = fallback.term_tolerance_years
        flexible = self._retrieve(vector, requirements, tolerance)
        return SearchResult(flexible, tolerance if flexible else 0)

    def _retrieve(self, vector, requirements, tolerance) -> list[Hit]:
        start = perf_counter()
        filters = requirements.filters(tolerance, self.documents)
        LOG.info("metadata_filter_construction latency_ms=%.2f", (perf_counter() - start) * 1000)
        start = perf_counter()
        hits = self.repository.search_with_filters(vector, self.config.top_k, filters)
        LOG.info("filtered_vector_search latency_ms=%.2f", (perf_counter() - start) * 1000)
        threshold = self.config.relevance_threshold
        return [
            hit
            for hit in hits
            if all(f.matches(hit.document) for f in filters)
            and (threshold is None or hit.score >= threshold)
        ]
