from __future__ import annotations

import json

from langchain_core.messages import HumanMessage

from aea.agents.llm import get_chat_model
from aea.config import Settings
from aea.orchestration.state import AEAState
from aea.rag.chunking import chunk_text
from aea.tools.web_search import tavily_search


def node_research_web(state: AEAState, *, settings: Settings) -> AEAState:
    company = state.get("company", "").strip()
    if not company:
        raise ValueError("company is required")

    if not settings.tavily_api_key:
        # No web search; return empty findings.
        return {"web_findings": []}

    query = f"{company} latest news, earnings, major risks, catalysts"
    try:
        results = tavily_search(query, api_key=settings.tavily_api_key, max_results=5)
        return {"web_findings": results}
    except Exception as e:  # noqa: BLE001
        # Key mastery metric: don't crash on broken external calls.
        return {"web_findings": [{"title": "WEB_SEARCH_ERROR", "url": None, "content": str(e)}]}


def node_analyze_pdf(state: AEAState, *, settings: Settings) -> AEAState:
    """Chunk the PDF text and extract structured findings.

    This is a lightweight RAG-style step: map (chunk extraction) -> reduce (combine findings).
    """
    model = get_chat_model(settings)

    pdf_text = (state.get("pdf_text") or "").strip()
    if not pdf_text:
        return {"pdf_findings_markdown": "(No PDF text extracted; skipping PDF analysis.)"}

    chunks = chunk_text(pdf_text, max_chars=2200, overlap_chars=200)
    # Keep it bounded for cost/latency.
    chunks = chunks[:10]

    per_chunk: list[str] = []
    for idx, chunk in enumerate(chunks, start=1):
        prompt = (
            "You are a financial analyst. From the following 10-K/earnings text chunk, extract only facts.\n"
            "Return Markdown with bullets under:\n"
            "- Financial Highlights\n"
            "- Risks\n"
            "- Notable Notes\n"
            "Each bullet must end with a citation like [PDF#" + str(idx) + "].\n\n"
            f"Chunk [PDF#{idx}]:\n{chunk}\n"
        )
        resp = model.invoke([HumanMessage(content=prompt)])
        per_chunk.append(resp.content.strip())

    reduce_prompt = (
        "Combine the following per-chunk findings into a single concise Markdown section.\n"
        "Rules:\n"
        "- Deduplicate bullets.\n"
        "- Keep citations like [PDF#3] on each bullet.\n"
        "- Organize into Financial Highlights / Risks / Notable Notes.\n\n"
        + "\n\n---\n\n".join(per_chunk)
    )
    reduced = model.invoke([HumanMessage(content=reduce_prompt)]).content
    return {"pdf_findings_markdown": reduced}


def node_draft_memo(state: AEAState, *, settings: Settings) -> AEAState:
    model = get_chat_model(settings)

    company = state.get("company", "")
    pdf_text = state.get("pdf_text", "")
    pdf_findings = state.get("pdf_findings_markdown", "")
    web_findings = state.get("web_findings", [])

    web_compact = json.dumps(
        [
            {"title": r.get("title"), "url": r.get("url"), "content": (r.get("content") or "")[:800]}
            for r in web_findings
        ],
        ensure_ascii=False,
    )

    prompt = (
        "You are an Autonomous Enterprise Analyst. Draft an investment memo in Markdown.\n\n"
        "Rules:\n"
        "- Clearly separate: Thesis, Financial Highlights, Catalysts, Risks, Recommendation.\n"
        "- When using web info, include URLs inline.\n"
        "- When using PDF info, include citations like [PDF#3].\n"
        "- If PDF text is missing/empty, say so and proceed with limited confidence.\n\n"
        f"Company: {company}\n\n"
        f"Web findings (JSON):\n{web_compact}\n\n"
        f"PDF findings (preferred):\n{pdf_findings}\n\n"
        f"PDF text (fallback excerpt):\n{pdf_text[:8000]}\n"
    )

    resp = model.invoke([HumanMessage(content=prompt)])
    return {"memo_markdown": resp.content}


def node_critique_memo(state: AEAState, *, settings: Settings) -> AEAState:
    model = get_chat_model(settings)

    memo = state.get("memo_markdown", "")
    prompt = (
        "You are a skeptical reviewer. Critique the memo for hallucinations and missing citations.\n"
        "Return Markdown with:\n"
        "- Hallucination Risks (bullets)\n"
        "- Missing Citations (bullets)\n"
        "- Suggested Fixes (bullets)\n"
        "- Verdict: ACCEPTABLE or NEEDS_REVISION\n\n"
        f"Memo:\n{memo}\n"
    )

    resp = model.invoke([HumanMessage(content=prompt)])
    return {"critique_markdown": resp.content}


def should_revise(state: AEAState, *, settings: Settings) -> str:
    critique = (state.get("critique_markdown") or "").upper()
    verdict_needs = "NEEDS_REVISION" in critique
    iterations = int(state.get("iterations") or 0)

    if verdict_needs and iterations < max(1, settings.max_iterations):
        return "revise"
    return "finalize"


def node_revise_memo(state: AEAState, *, settings: Settings) -> AEAState:
    model = get_chat_model(settings)

    memo = state.get("memo_markdown", "")
    critique = state.get("critique_markdown", "")
    iterations = int(state.get("iterations") or 0) + 1

    prompt = (
        "Revise the investment memo based on the critique.\n"
        "Rules:\n"
        "- Fix missing citations and remove/qualify any speculative claims.\n"
        "- Preserve Markdown structure.\n"
        "- Keep it concise.\n\n"
        f"Critique:\n{critique}\n\n"
        f"Memo to revise:\n{memo}\n"
    )
    resp = model.invoke([HumanMessage(content=prompt)])
    return {"memo_markdown": resp.content, "iterations": iterations}


def node_finalize(state: AEAState, *, settings: Settings) -> AEAState:
    # For now, finalize by appending critique. A later iteration can implement a revise loop.
    memo = state.get("memo_markdown", "")
    critique = state.get("critique_markdown", "")

    final = memo.strip() + "\n\n---\n\n## Self-Critique\n\n" + critique.strip() + "\n"
    return {"final_markdown": final}
