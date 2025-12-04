from __future__ import annotations

from pathlib import Path

from fastapi import UploadFile

from .storage import StorageService


class FileLoader:
    """Handles persistence of uploaded documents through the storage layer."""

    def __init__(self, storage: StorageService) -> None:
        self.storage = storage

    async def save_upload(self, file: UploadFile) -> Path:
        data = await file.read()
        filename = Path(file.filename or "uploaded_file").name
        return self.storage.save_file(filename, data)
