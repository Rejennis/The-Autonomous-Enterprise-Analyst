from __future__ import annotations

from typing import Any, TypedDict


class AEAState(TypedDict, total=False):
    company: str
    pdf_text: str
    pdf_findings_markdown: str
    web_findings: list[dict[str, Any]]
    memo_markdown: str
    critique_markdown: str
    final_markdown: str

    iterations: int
