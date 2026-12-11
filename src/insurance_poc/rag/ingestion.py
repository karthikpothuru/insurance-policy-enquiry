"""Build, verify and report a complete ephemeral policy index."""

import json
from contextlib import suppress
from dataclasses import asdict, dataclass
from pathlib import Path
from threading import RLock
from time import perf_counter

from langchain_core.documents import Document

from insurance_poc.config import Settings
from insurance_poc.exceptions import DatasetError, IngestionError, ProviderError
from insurance_poc.providers.embeddings import EmbeddingProvider, unit_vectors
from insurance_poc.providers.vector_store import VectorRepository, create_repository
from insurance_poc.rag.dataset import read_source, transform


@dataclass
class IngestionReport:
    vector_provider: str
    embedding_provider: str
    embedding_model: str
    fingerprint: str | None = None
    source_count: int = 0
    validated_count: int = 0
    embedded_count: int = 0
    indexed_count: int = 0
    dimensions: int | None = None
    failed_records: int = 0
    validation_seconds: float = 0.0
    embedding_seconds: float = 0.0
    indexing_seconds: float = 0.0
    total_seconds: float = 0.0
    ready: bool = False
    failure: str | None = None
    ephemeral: bool = True

    def write(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(asdict(self), indent=2) + "\n", encoding="utf-8")


class Ingestion:
    def __init__(self, settings: Settings, embedding: EmbeddingProvider, factory=create_repository):
        self.settings = settings
        self.embedding = embedding
        self.factory = factory
        self.repository: VectorRepository | None = None
        self.documents: tuple[Document, ...] = ()
        self.report = IngestionReport(
            settings.vector_store.provider,
            embedding.provider,
            embedding.model,
        )
        self._lock = RLock()

    def run(self) -> VectorRepository:
        with self._lock:
            if self.repository is None:
                self._build()
            return self.repository

    def _build(self) -> None:
        config = self.settings.embedding
        report = self.report = IngestionReport(
            self.settings.vector_store.provider,
            self.embedding.provider,
            self.embedding.model,
        )
        start = perf_counter()
        staging = None
        try:
            source = read_source(self.settings.dataset.path)
            report.fingerprint, report.source_count = source.fingerprint, source.count
            docs = transform(source)
            report.validated_count = len(docs)
            report.validation_seconds = perf_counter() - start

            embedding_start = perf_counter()
            try:
                expected = None if config.dimensions == "auto" else config.dimensions
                probe = unit_vectors([self.embedding.embed_query("insurance policy")], expected)
                report.dimensions = probe.shape[1]
                vectors = []
                for offset in range(0, len(docs), config.batch_size):
                    batch = docs[offset : offset + config.batch_size]
                    matrix = unit_vectors(
                        self.embedding.embed_documents([doc.page_content for doc in batch]),
                        report.dimensions,
                    )
                    if len(matrix) != len(batch):
                        raise IngestionError("Embedding provider returned a partial batch.")
                    vectors.extend(matrix)
                    report.embedded_count = len(vectors)
            finally:
                report.embedding_seconds = perf_counter() - embedding_start
            index_start = perf_counter()
            staging = self.factory(self.settings.vector_store, report.dimensions)
            staging.initialize()
            staging.add_documents(docs, vectors)
            report.indexed_count = staging.count()
            indexed = staging.get_by_ids([doc.id for doc in docs])
            if report.indexed_count != len(docs) or indexed != docs:
                raise IngestionError("Index count, policy IDs or stored content did not validate.")
            report.indexing_seconds = perf_counter() - index_start
            self.repository = staging
            self.documents = tuple(indexed)
            report.ready = True
        except Exception as error:
            report.failure = type(error).__name__
            report.failed_records = report.source_count
            if staging is not None:
                with suppress(Exception):
                    staging.close()
            report.indexed_count = 0
            if isinstance(error, (DatasetError, IngestionError, ProviderError)):
                raise
            raise IngestionError("Could not build the ephemeral policy index.") from None
        finally:
            report.total_seconds = perf_counter() - start

    def close(self) -> None:
        with self._lock:
            if self.repository is not None:
                self.repository.close()
                self.repository = None
                self.documents = ()
                self.report.ready = False
