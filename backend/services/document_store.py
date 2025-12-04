from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional
from uuid import uuid4

from backend.schemas import DocumentMetadata


class DocumentStore:
    """Persists lightweight metadata about ingested documents."""

    def __init__(self, manifest_path: str | Path) -> None:
        self.manifest_path = Path(manifest_path)
        self.manifest_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.manifest_path.exists():
            self.manifest_path.write_text("[]", encoding="utf-8")

    def _load(self) -> List[DocumentMetadata]:
        raw = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        return [DocumentMetadata(**doc) for doc in raw]

    def _persist(self, docs: List[DocumentMetadata]) -> None:
        payload = [doc.dict() for doc in docs]
        self.manifest_path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")

    def register(self, filename: str, path: Path, document_id: Optional[str] = None) -> DocumentMetadata:
        docs = self._load()
        existing = next((doc for doc in docs if doc.filename == filename), None)
        doc_id = document_id or (existing.document_id if existing else str(uuid4()))
        metadata = DocumentMetadata(
            document_id=doc_id,
            filename=filename,
            path=str(path),
            created_at=existing.created_at if existing else datetime.now(timezone.utc),
        )
        docs = [doc for doc in docs if doc.document_id != doc_id]
        docs.append(metadata)
        self._persist(docs)
        return metadata

    def list_documents(self) -> List[DocumentMetadata]:
        return sorted(self._load(), key=lambda doc: doc.created_at)

    def get_by_filename(self, filename: str) -> Optional[DocumentMetadata]:
        for doc in self._load():
            if doc.filename == filename:
                return doc
        return None

    def get_by_id(self, document_id: str) -> Optional[DocumentMetadata]:
        for doc in self._load():
            if doc.document_id == document_id:
                return doc
        return None
