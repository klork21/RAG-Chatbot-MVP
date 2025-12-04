from __future__ import annotations

import uuid
from typing import Any, Dict, Iterable, List, Optional

from qdrant_client import QdrantClient
from qdrant_client.http import models as rest

from backend.services.config import Settings


class VectorStoreClient:
    """Wrapper for Qdrant operations."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key)
        self.collection = settings.qdrant_collection_name
        self.dimension = settings.embedding_dimension
        self._ensure_collection()

    def _ensure_collection(self) -> None:
        try:
            self.client.get_collection(self.collection)
        except Exception:  # pragma: no cover - network heavy
            self.client.create_collection(
                collection_name=self.collection,
                vectors_config=rest.VectorParams(size=self.dimension, distance=rest.Distance.COSINE),
            )

    def upsert_chunks(
        self,
        document_id: str,
        filename: str,
        chunks: List[str],
        vectors: List[List[float]],
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        payloads = []
        try:
            base_uuid = uuid.UUID(document_id)
        except ValueError:
            base_uuid = uuid.uuid5(uuid.NAMESPACE_URL, document_id)

        for idx, (chunk, vector) in enumerate(zip(chunks, vectors)):
            payload: Dict[str, Any] = {
                "document_id": document_id,
                "chunk_id": f"{document_id}:{idx}",
                "filename": filename,
                "text": chunk,
                "chunk_index": idx,
            }
            if metadata:
                payload.update(metadata)
            point_id = uuid.uuid5(base_uuid, str(idx))
            payloads.append(
                rest.PointStruct(id=str(point_id), vector=vector, payload=payload)
            )
        if payloads:
            self.client.upsert(collection_name=self.collection, points=payloads)

    def search(self, vector: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        results = self.client.search(
            collection_name=self.collection,
            query_vector=vector,
            limit=top_k,
            with_payload=True,
        )
        formatted: List[Dict[str, Any]] = []
        for hit in results:
            payload = hit.payload or {}
            formatted.append(
                {
                    "score": hit.score,
                    "payload": payload,
                }
            )
        return formatted

    def delete_document(self, document_id: str) -> None:
        self.client.delete(
            collection_name=self.collection,
            points_selector=rest.Filter(
                must=[
                    rest.FieldCondition(
                        key="document_id",
                        match=rest.MatchValue(value=document_id),
                    )
                ]
            ),
        )

    def list_documents(self, limit: int = 1000) -> List[Dict[str, Any]]:
        docs: Dict[str, Dict[str, Any]] = {}
        offset: Optional[str] = None
        while True:
            points, next_page = self.client.scroll(
                collection_name=self.collection,
                scroll_filter=None,
                with_payload=True,
                with_vectors=False,
                limit=128,
                offset=offset,
            )
            for point in points:
                payload = point.payload or {}
                doc_id = payload.get("document_id")
                if not doc_id:
                    continue
                docs.setdefault(
                    doc_id,
                    {
                        "document_id": doc_id,
                        "filename": payload.get("filename"),
                        "chunks": 0,
                    },
                )
                docs[doc_id]["chunks"] += 1
            if not next_page or len(docs) >= limit:
                break
            offset = next_page
        return list(docs.values())
