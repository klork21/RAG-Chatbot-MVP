from __future__ import annotations

from pathlib import Path
from typing import Iterable

from docx import Document
from PyPDF2 import PdfReader


class TextExtractor:
    """Extracts plaintext from supported file formats."""

    SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}

    def extract(self, path: Path) -> str:
        suffix = path.suffix.lower()
        if suffix not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(f"Unsupported file type: {suffix}")
        if suffix == ".pdf":
            return self._extract_pdf(path)
        if suffix == ".docx":
            return self._extract_docx(path)
        return path.read_text(encoding="utf-8", errors="ignore")

    def _extract_pdf(self, path: Path) -> str:
        reader = PdfReader(str(path))
        texts = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(texts)

    def _extract_docx(self, path: Path) -> str:
        document = Document(str(path))
        paragraphs: Iterable[str] = (para.text for para in document.paragraphs)
        return "\n".join(paragraphs)
