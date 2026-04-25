from __future__ import annotations

from io import BytesIO
from typing import Iterable

from pypdf import PdfReader


def load_pdf_text(file_bytes: bytes) -> str:
    """Extract text from a PDF file uploaded as bytes."""
    reader = PdfReader(BytesIO(file_bytes))
    pages: list[str] = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = text.strip()
        if text:
            pages.append(f"[Page {page_number}]\n{text}")

    return "\n\n".join(pages)


def load_text_files(files: Iterable[tuple[str, bytes]]) -> str:
    """Load plain text files uploaded as bytes."""
    documents: list[str] = []

    for filename, file_bytes in files:
        text = file_bytes.decode("utf-8", errors="ignore").strip()
        if text:
            documents.append(f"[File: {filename}]\n{text}")

    return "\n\n".join(documents)
