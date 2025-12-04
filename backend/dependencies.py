from __future__ import annotations

from functools import lru_cache

from backend.services.chunker import Chunker
from backend.services.config import Settings, get_settings
from backend.services.document_store import DocumentStore
from backend.services.embeddings import EmbeddingService
from backend.services.file_loader import FileLoader
from backend.services.llm_client import LLMClient
from backend.services.qdrant_client import VectorStoreClient
from backend.services.rag_pipeline import RagPipeline
from backend.services.storage import LocalStorageService
from backend.services.text_extractor import TextExtractor


@lru_cache()
def get_settings_cached() -> Settings:
    return get_settings()


@lru_cache()
def get_storage_service() -> LocalStorageService:
    settings = get_settings_cached()
    return LocalStorageService(settings.storage_path)


@lru_cache()
def get_document_store() -> DocumentStore:
    settings = get_settings_cached()
    return DocumentStore(settings.document_manifest_path)


@lru_cache()
def get_text_extractor() -> TextExtractor:
    return TextExtractor()


@lru_cache()
def get_chunker() -> Chunker:
    settings = get_settings_cached()
    return Chunker(chunk_size=settings.chunk_size, chunk_overlap=settings.chunk_overlap)


@lru_cache()
def get_embedding_service() -> EmbeddingService:
    settings = get_settings_cached()
    return EmbeddingService(settings)


@lru_cache()
def get_vector_store() -> VectorStoreClient:
    settings = get_settings_cached()
    return VectorStoreClient(settings)


@lru_cache()
def get_llm_client() -> LLMClient:
    settings = get_settings_cached()
    return LLMClient(settings)


@lru_cache()
def get_file_loader() -> FileLoader:
    return FileLoader(get_storage_service())


@lru_cache()
def get_rag_pipeline() -> RagPipeline:
    settings = get_settings_cached()
    return RagPipeline(
        settings=settings,
        file_loader=get_file_loader(),
        text_extractor=get_text_extractor(),
        chunker=get_chunker(),
        embedding_service=get_embedding_service(),
        vector_store=get_vector_store(),
        document_store=get_document_store(),
    )