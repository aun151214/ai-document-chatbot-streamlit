from __future__ import annotations


def split_text(text: str, chunk_size: int = 900, overlap: int = 150) -> list[str]:
    """Split long text into overlapping chunks for retrieval."""
    if not text.strip():
        return []

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be >= 0 and smaller than chunk_size")

    clean_text = " ".join(text.split())
    chunks: list[str] = []
    start = 0

    while start < len(clean_text):
        end = start + chunk_size
        chunk = clean_text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += chunk_size - overlap

    return chunks
