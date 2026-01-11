from __future__ import annotations

from pypdf import PdfReader


def extract_text_from_pdf_bytes(pdf_bytes: bytes, max_pages: int | None = None) -> str:
    reader = PdfReader(pdf_bytes)
    texts: list[str] = []

    page_count = len(reader.pages)
    limit = page_count if max_pages is None else min(page_count, max_pages)

    for i in range(limit):
        page = reader.pages[i]
        text = page.extract_text() or ""
        if text.strip():
            texts.append(text)

    return "\n\n".join(texts).strip()
