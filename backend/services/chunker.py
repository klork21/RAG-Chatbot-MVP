class Chunker:
    """Splits text into overlapping windows for embedding."""

    def __init__(self, chunk_size: int = 800, chunk_overlap: float = 0.2) -> None:
        self.chunk_size = max(chunk_size, 100)
        self.chunk_overlap = max(0.0, min(chunk_overlap, 0.9))

    def chunk(self, text: str) -> list[str]:
        words = text.split()
        if not words:
            return []
        step = int(self.chunk_size * (1 - self.chunk_overlap))
        if step <= 0:
            step = self.chunk_size
        chunks: list[str] = []
        start = 0
        while start < len(words):
            end = start + self.chunk_size
            chunk_words = words[start:end]
            chunks.append(" ".join(chunk_words))
            if end >= len(words):
                break
            start += step
        return chunks
