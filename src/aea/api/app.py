from __future__ import annotations

from fastapi import FastAPI, File, Form, UploadFile

from aea.config import load_settings
from aea.api.integrations import router as integrations_router
from aea.orchestration.graph import build_graph
from aea.tools.pdf import extract_text_from_pdf_bytes

app = FastAPI(title="Autonomous Enterprise Analyst")
app.include_router(integrations_router)


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/analyze")
async def analyze(company: str = Form(...), pdf: UploadFile = File(...)):
    settings = load_settings()
    graph = build_graph(settings)

    pdf_bytes = await pdf.read()
    pdf_text = extract_text_from_pdf_bytes(pdf_bytes, max_pages=20)

    state = {"company": company, "pdf_text": pdf_text}
    result = graph.invoke(state)

    return {
        "company": company,
        "final_markdown": result.get("final_markdown", ""),
        "has_web": bool(settings.tavily_api_key),
    }
