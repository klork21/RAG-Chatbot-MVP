from __future__ import annotations

from pathlib import Path
from typing import Protocol


class StorageService(Protocol):
    def save_file(self, filename: str, data: bytes) -> Path:
        ...

    def list_files(self) -> list[Path]:
        ...

    def get_file(self, filename: str) -> Path:
        ...


class LocalStorageService:
    """Filesystem-backed storage used for the MVP."""

    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def save_file(self, filename: str, data: bytes) -> Path:
        destination = self.root / filename
        destination.write_bytes(data)
        return destination

    def list_files(self) -> list[Path]:
        return sorted([path for path in self.root.glob("**/*") if path.is_file()])

    def get_file(self, filename: str) -> Path:
        path = self.root / filename
        if not path.exists():  # pragma: no cover - simple guard
            raise FileNotFoundError(filename)
        return path
