from __future__ import annotations

from pathlib import Path
from typing import Any, Callable, List, Optional

from fastapi import UploadFile

from backend.schemas import DocumentMetadata, SearchChunk
from backend.services.chunker import Chunker
from backend.services.document_store import DocumentStore
from backend.services.embeddings import EmbeddingService
from backend.services.file_loader import FileLoader
from backend.services.qdrant_client import VectorStoreClient
from backend.services.text_extractor import TextExtractor
from backend.services.config import Settings


class RagPipeline:
    """Coordinates ingestion and retrieval flows."""

    def __init__(
        self,
        settings: Settings,
        file_loader: FileLoader,
        text_extractor: TextExtractor,
        chunker: Chunker,
        embedding_service: EmbeddingService,
        vector_store: VectorStoreClient,
        document_store: DocumentStore,
    ) -> None:
        self.settings = settings
        self.file_loader = file_loader
        self.text_extractor = text_extractor
        self.chunker = chunker
        self.embedding_service = embedding_service
        self.vector_store = vector_store
        self.document_store = document_store
        self.reranker: Optional[Callable[[List[SearchChunk]], List[SearchChunk]]] = None

    def set_reranker(self, reranker: Callable[[List[SearchChunk]], List[SearchChunk]]) -> None:
        self.reranker = reranker

    async def ingest_upload(
        self, upload: UploadFile, metadata: Optional[dict[str, Any]] = None
    ) -> tuple[DocumentMetadata, int]:
        saved_path = await self.file_loader.save_upload(upload)
        document_record = self.document_store.register(upload.filename, saved_path)
        text = self.text_extractor.extract(saved_path)
        chunks = self.chunker.chunk(text)
        if not chunks:
            raise ValueError("No textual content extracted from file")
        vectors = self.embedding_service.embed_texts(chunks)
        if len(vectors) != len(chunks):
            raise RuntimeError("Embedding service returned unexpected vector count")
        self.vector_store.delete_document(document_record.document_id)
        self.vector_store.upsert_chunks(
            document_id=document_record.document_id,
            filename=document_record.filename,
            chunks=chunks,
            vectors=vectors,
            metadata=metadata or {},
        )
        return document_record, len(chunks)

    def retrieve(self, query: str, top_k: Optional[int] = None) -> List[SearchChunk]:
        vectors = self.embedding_service.embed_texts([query])
        if not vectors:
            return []
        hits = self.vector_store.search(vectors[0], top_k or self.settings.retrieval_top_k)
        results = [
            SearchChunk(
                chunk_id=hit["payload"].get("chunk_id"),
                document_id=hit["payload"].get("document_id"),
                filename=hit["payload"].get("filename"),
                text=hit["payload"].get("text", ""),
                score=hit.get("score", 0.0),
            )
            for hit in hits
            if hit.get("payload")
        ]
        if self.reranker:
            return self.reranker(results)
        return results

    def list_documents(self) -> List[DocumentMetadata]:
        return self.document_store.list_documents()

    async def reindex_all(self) -> int:
        count = 0
        for document in self.document_store.list_documents():
            path = Path(document.path)
            if not path.exists():  # pragma: no cover - filesystem guard
                continue
            text = self.text_extractor.extract(path)
            chunks = self.chunker.chunk(text)
            if not chunks:
                continue
            vectors = self.embedding_service.embed_texts(chunks)
            if not vectors:
                continue
            self.vector_store.delete_document(document.document_id)
            self.vector_store.upsert_chunks(
                document_id=document.document_id,
                filename=document.filename,
                chunks=chunks,
                vectors=vectors,
            )
            count += 1
        return count
