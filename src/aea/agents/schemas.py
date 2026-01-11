from __future__ import annotations

from pydantic import BaseModel, Field


class InvestmentMemo(BaseModel):
    company: str = Field(..., description="Company name")
    thesis: str = Field(..., description="Core investment thesis")
    catalysts: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    financial_highlights: list[str] = Field(default_factory=list)
    recommendation: str = Field(..., description="Buy/Hold/Sell-style recommendation")
    confidence: float = Field(..., ge=0.0, le=1.0)


class MemoCritique(BaseModel):
    hallucination_risks: list[str] = Field(default_factory=list)
    missing_citations: list[str] = Field(default_factory=list)
    suggested_fixes: list[str] = Field(default_factory=list)
    is_acceptable: bool
